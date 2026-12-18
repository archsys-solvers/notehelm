"""Local MCP server (stdio, JSON-RPC 2.0) that lets AI agents use the vault with its safety rules built in.

Zero dependencies: messages are newline-delimited JSON on stdin/stdout, logs go to stderr.
"""

from __future__ import annotations

import contextlib
import json
import re
import shlex
import shutil
import sys
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, TextIO

from . import __version__
from .backup import format_backup_plan, prepare_backup
from .doctor import format_doctor_report, is_sensitive_path, run_doctor, scan_text_for_secrets
from .progress import format_progress_table, scan_projects, sync_start_here_progress
from .status import collect_status, format_status
from .vault import (
    build_note_index,
    build_project_context,
    capture_to_inbox,
    extract_date_hint,
    extract_title,
    format_context_markdown,
    search_vault,
)

SUPPORTED_PROTOCOL_VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
LATEST_PROTOCOL_VERSION = SUPPORTED_PROTOCOL_VERSIONS[0]
STRUCTURED_CONTENT_SINCE = "2025-06-18"

PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603

MAX_NOTE_BYTES = 256 * 1024
MAX_AGENTS_CHARS = 6000
MAX_DECISIONS = 10

FIELD_RES = {
    name: re.compile(rf"^\*\*{name}:\*\*\s*(.+)$", re.MULTILINE)
    for name in ("Status", "Date", "Project", "Replaces")
}


class ToolError(Exception):
    """A tool problem the agent should see and can fix (returned with isError, not as a protocol error)."""


class RpcError(Exception):
    def __init__(self, code: int, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass
class ToolResult:
    text: str
    data: dict[str, Any] | None = None


@dataclass
class Tool:
    name: str
    title: str
    description: str
    input_schema: dict[str, Any]
    handler: Callable[["McpServer", dict[str, Any]], ToolResult]
    read_only: bool = True
    destructive: bool = False
    idempotent: bool = True
    open_world: bool = False

    def describe(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "title": self.title,
            "description": self.description,
            "inputSchema": self.input_schema,
            "annotations": {
                "title": self.title,
                "readOnlyHint": self.read_only,
                "destructiveHint": self.destructive,
                "idempotentHint": self.idempotent,
                "openWorldHint": self.open_world,
            },
        }


# --------------------------------------------------------------------------- argument helpers


def _arg_str(args: dict[str, Any], name: str, *, required: bool = False, max_len: int = 2000) -> str | None:
    value = args.get(name)
    if value is None:
        if required:
            raise ToolError(f"Missing required argument: {name}")
        return None
    if not isinstance(value, str):
        raise ToolError(f"Argument '{name}' must be a string.")
    value = value.strip()
    if required and not value:
        raise ToolError(f"Argument '{name}' must not be empty.")
    if len(value) > max_len:
        raise ToolError(f"Argument '{name}' is too long (max {max_len} characters).")
    return value or None


def _arg_int(args: dict[str, Any], name: str, default: int, low: int, high: int) -> int:
    value = args.get(name, default)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ToolError(f"Argument '{name}' must be an integer.")
    return max(low, min(high, value))


def _arg_bool(args: dict[str, Any], name: str, default: bool = False) -> bool:
    value = args.get(name, default)
    if not isinstance(value, bool):
        raise ToolError(f"Argument '{name}' must be true or false.")
    return value


def _schema(properties: dict[str, Any] | None = None, required: list[str] | None = None) -> dict[str, Any]:
    schema: dict[str, Any] = {"type": "object", "properties": properties or {}, "additionalProperties": False}
    if required:
        schema["required"] = required
    return schema


# --------------------------------------------------------------------------- read-only tools


def _tool_vault_status(server: "McpServer", args: dict[str, Any]) -> ToolResult:
    status = collect_status(server.vault)
    return ToolResult(format_status(status, color=False), status.to_dict())


def _tool_search(server: "McpServer", args: dict[str, Any]) -> ToolResult:
    query = _arg_str(args, "query", required=True, max_len=500)
    assert query is not None
    limit = _arg_int(args, "limit", 10, 1, 50)
    hits = [h for h in search_vault(server.vault, query, limit=limit + 5) if not is_sensitive_path(h.rel_path)][:limit]
    if not hits:
        return ToolResult(
            f'No notes match "{query}". Searched every Markdown note in the vault except Templates/. '
            "Tell the user it was not found instead of guessing.",
            {"query": query, "hits": []},
        )
    lines = [f'{len(hits)} note(s) match "{query}". Cite the path (and date when shown) for anything you use:', ""]
    for hit in hits:
        date = f" · source date {hit.source_date}" if hit.source_date else ""
        lines.append(f"- `{hit.rel_path}:{hit.line_no}` ({hit.title}){date}")
        lines.append(f"  {hit.snippet}")
    return ToolResult("\n".join(lines), {"query": query, "hits": [h.__dict__ for h in hits]})


def _tool_project_context(server: "McpServer", args: dict[str, Any]) -> ToolResult:
    project = _arg_str(args, "project", required=True, max_len=200)
    assert project is not None
    ctx = build_project_context(server.vault, project)
    if ctx is None:
        projects_dir = server.vault / "10 Projects"
        names = sorted(p.stem for p in projects_dir.glob("*.md")) if projects_dir.is_dir() else []
        available = ", ".join(names) if names else "none"
        raise ToolError(f'No project hub matches "{project}" in 10 Projects/. Available projects: {available}.')
    return ToolResult(format_context_markdown(ctx), ctx)


def _tool_list_projects(server: "McpServer", args: dict[str, Any]) -> ToolResult:
    projects = scan_projects(server.vault)
    return ToolResult(
        format_progress_table(projects, markdown=True),
        {"projects": [p.to_dict() for p in projects]},
    )


def _decision_field(text: str, name: str) -> str | None:
    match = FIELD_RES[name].search(text)
    return match.group(1).strip() if match else None


def _tool_find_decision(server: "McpServer", args: dict[str, Any]) -> ToolResult:
    query = _arg_str(args, "query", max_len=300) or ""
    terms = [t.casefold() for t in query.split() if t]
    folder = server.vault / "30 Decisions"
    found: list[dict[str, Any]] = []
    if folder.is_dir():
        for path in sorted(folder.glob("*.md"), key=lambda p: p.name.lower()):
            try:
                text = path.read_text(encoding="utf-8")
            except OSError:
                continue
            haystack = f"{path.stem}\n{text}".casefold()
            if terms and not all(term in haystack for term in terms):
                continue
            found.append(
                {
                    "path": path.relative_to(server.vault).as_posix(),
                    "title": extract_title(path, text),
                    "status": _decision_field(text, "Status"),
                    "date": _decision_field(text, "Date"),
                    "project": _decision_field(text, "Project"),
                    "replaces": _decision_field(text, "Replaces"),
                    "content": text.strip(),
                }
            )
    total = len(found)
    found = found[:MAX_DECISIONS]
    if not found:
        scope = f'matching "{query}" ' if query else ""
        return ToolResult(
            f"No decision notes {scope}in 30 Decisions/. Report it as not found; do not invent a decision.",
            {"query": query, "decisions": []},
        )
    lines = [
        f"{total} decision note(s){' matching ' + repr(query) if query else ''}. "
        "Quote the original wording and keep the status (proposed / confirmed / replaced) as written.",
    ]
    if total > len(found):
        lines.append(f"Showing the first {len(found)}; narrow the query to see the rest.")
    for d in found:
        meta = " · ".join(
            part
            for part in (
                f"status: {d['status']}" if d["status"] else "",
                f"date: {d['date']}" if d["date"] else "",
                f"project: {d['project']}" if d["project"] else "",
                f"replaces: {d['replaces']}" if d["replaces"] else "",
            )
            if part
        )
        lines.extend(["", f"### `{d['path']}`", meta, "", d["content"]])
    return ToolResult("\n".join(lines), {"query": query, "total": total, "decisions": found})


def _resolve_note(vault: Path, raw: str) -> Path:
    cleaned = raw.strip().replace("\\", "/")
    if Path(cleaned).is_absolute() or re.match(r"^[A-Za-z]:/", cleaned):
        raise ToolError("Use a path relative to the vault, for example `10 Projects/NoteHelm.md`.")
    rel_text = cleaned if cleaned.lower().endswith(".md") else f"{cleaned}.md"
    target = (vault / rel_text).resolve()
    try:
        target.relative_to(vault)
    except ValueError:
        raise ToolError("That path is outside the vault.") from None

    if not target.is_file():
        if "/" in cleaned:
            raise ToolError(f"Note not found: {raw}. Use search_vault to find the right path.")
        hit = build_note_index(vault).get(Path(rel_text).stem.casefold())
        if hit is None:
            raise ToolError(f"No note named '{raw}'. Use search_vault to find the right path.")
        target = hit.resolve()
        try:
            target.relative_to(vault)
        except ValueError:
            raise ToolError("That note resolves outside the vault.") from None

    rel = target.relative_to(vault)
    if any(part.startswith(".") for part in rel.parts):
        raise ToolError("Hidden folders are not shared over MCP.")
    if is_sensitive_path(rel.as_posix()):
        raise ToolError(f"`{rel.as_posix()}` is machine-local and is not shared over MCP.")
    if target.stat().st_size > MAX_NOTE_BYTES:
        raise ToolError(f"`{rel.as_posix()}` is larger than {MAX_NOTE_BYTES // 1024} KB; open it directly instead.")
    return target


def _tool_read_note(server: "McpServer", args: dict[str, Any]) -> ToolResult:
    raw = _arg_str(args, "path", required=True, max_len=500)
    assert raw is not None
    target = _resolve_note(server.vault, raw)
    text = target.read_text(encoding="utf-8", errors="replace")
    rel = target.relative_to(server.vault).as_posix()
    date = extract_date_hint(text)
    header = f"Source: `{rel}`" + (f" · source date {date}" if date else "")
    return ToolResult(
        f"{header}\n\n{text.strip()}",
        {"path": rel, "title": extract_title(target, text), "source_date": date, "content": text},
    )


def _tool_check_health(server: "McpServer", args: dict[str, Any]) -> ToolResult:
    check_remote = _arg_bool(args, "check_remote", False)
    report = run_doctor(server.vault, check_remote=check_remote)
    return ToolResult(format_doctor_report(report), report.to_dict())


def _tool_preview_backup(server: "McpServer", args: dict[str, Any]) -> ToolResult:
    check_remote = _arg_bool(args, "check_remote", False)
    plan = prepare_backup(server.vault, check_remote=check_remote)
    note = (
        "\n\nThis is only a preview. NoteHelm never commits or pushes over MCP. "
        "If the user wants a backup, they run `notehelm backup --commit --push` themselves."
    )
    return ToolResult(format_backup_plan(plan) + note, plan.to_dict())


# --------------------------------------------------------------------------- write tools (hidden with --read-only)


def _tool_capture_inbox(server: "McpServer", args: dict[str, Any]) -> ToolResult:
    text = _arg_str(args, "text", required=True, max_len=20000)
    assert text is not None
    title = _arg_str(args, "title", max_len=120)
    source = _arg_str(args, "source", max_len=500)
    source_date = _arg_str(args, "source_date", max_len=100)

    findings = scan_text_for_secrets("capture", "\n".join(part for part in (title, text, source) if part))
    if findings:
        kinds = ", ".join(sorted({f.kind for f in findings}))
        raise ToolError(
            f"Refused: this looks like it contains a secret ({kinds}). Nothing was saved. "
            "Remove the secret and try again; secrets never go into the vault."
        )

    origin = source or (f"{server.client_name} via NoteHelm MCP" if server.client_name else "AI agent via NoteHelm MCP")
    path = capture_to_inbox(server.vault, text, title=title, source=origin, source_date=source_date)
    rel = path.relative_to(server.vault).as_posix()
    return ToolResult(
        f"Saved to `{rel}` as a new note (nothing was overwritten). "
        "It stays in 00 Inbox until the user sorts it.",
        {"path": rel, "origin": origin, "source_date": source_date or "unknown"},
    )


def _tool_update_progress(server: "McpServer", args: dict[str, Any]) -> ToolResult:
    apply = _arg_bool(args, "apply", False)
    if not (server.vault / "Start Here.md").is_file():
        raise ToolError("Start Here.md was not found in the vault, so there is no progress table to update.")
    projects = scan_projects(server.vault)
    table = format_progress_table(projects, markdown=True)
    data: dict[str, Any] = {"applied": apply, "projects": [p.to_dict() for p in projects]}
    if not apply:
        return ToolResult(
            "Preview only, nothing was written. Show this to the user and call again with apply=true "
            "only after they agree.\n\n" + table,
            data,
        )
    changed = sync_start_here_progress(server.vault)
    data["changed"] = changed
    head = "Updated the progress table in `Start Here.md`." if changed else "`Start Here.md` was already up to date."
    return ToolResult(f"{head}\n\n{table}", data)


def build_tools() -> list[Tool]:
    return [
        Tool(
            "vault_status",
            "Vault status",
            "One-screen overview of the second brain: health, git sync, inbox count, agent files, and progress "
            "for every project. Good first call in a new session.",
            _schema(),
            _tool_vault_status,
        ),
        Tool(
            "search_vault",
            "Search notes",
            "Search note titles, paths, and text. Returns cited `path:line` hits with source dates. "
            "Search before answering any question about the user's projects, decisions, or notes.",
            _schema(
                {
                    "query": {"type": "string", "description": "Words to search for (all must appear)."},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 10},
                },
                ["query"],
            ),
            _tool_search,
        ),
        Tool(
            "get_project_context",
            "Project context",
            "Return a project hub from 10 Projects/ plus every note it links to (decisions, runbooks) "
            "as one Markdown brief. Use it to resume work on a project.",
            _schema(
                {"project": {"type": "string", "description": "Project name or part of it, e.g. 'NoteHelm'."}},
                ["project"],
            ),
            _tool_project_context,
        ),
        Tool(
            "list_projects",
            "List projects",
            "Progress table for every project hub: status, done/total, progress bar, and next step.",
            _schema(),
            _tool_list_projects,
        ),
        Tool(
            "find_decision",
            "Find decisions",
            "Find recorded decisions in 30 Decisions/ with status, date, project, and original wording. "
            "Leave query empty to list all decisions.",
            _schema({"query": {"type": "string", "description": "Optional words to filter decisions."}}),
            _tool_find_decision,
        ),
        Tool(
            "read_note",
            "Read note",
            "Read one note by vault-relative path (e.g. `30 Decisions/Name the second-brain tool NoteHelm.md`) "
            "or by note name. Machine-local and hidden files are never returned.",
            _schema(
                {"path": {"type": "string", "description": "Vault-relative path or note name."}},
                ["path"],
            ),
            _tool_read_note,
        ),
        Tool(
            "check_vault_health",
            "Check vault health",
            "Run the vault doctor: broken wiki-links, leaked secrets (redacted), .gitignore rules, "
            "sensitive files in Git, and optionally GitHub backup visibility.",
            _schema(
                {
                    "check_remote": {
                        "type": "boolean",
                        "default": False,
                        "description": "Also confirm the GitHub backup repo is PRIVATE (uses gh CLI).",
                    }
                }
            ),
            _tool_check_health,
            open_world=True,
        ),
        Tool(
            "preview_backup",
            "Preview backup",
            "Show what a backup would include: doctor checks, changed files, and the diff. "
            "Read-only; it never commits or pushes.",
            _schema(
                {
                    "check_remote": {
                        "type": "boolean",
                        "default": False,
                        "description": "Also confirm the GitHub backup repo is PRIVATE (uses gh CLI).",
                    }
                }
            ),
            _tool_preview_backup,
            open_world=True,
        ),
        Tool(
            "capture_inbox",
            "Capture to inbox",
            "Save a new note in 00 Inbox with origin, source date, and capture date. Never overwrites a note. "
            "Only use it when the user asks to keep something. Text that looks like a secret is refused.",
            _schema(
                {
                    "text": {"type": "string", "description": "What to save."},
                    "title": {"type": "string", "description": "Optional short title (becomes the file name)."},
                    "source": {"type": "string", "description": "Where it came from (URL, chat, PR, book)."},
                    "source_date": {"type": "string", "description": "Original date if known, e.g. '18 Dec 2026'."},
                },
                ["text"],
            ),
            _tool_capture_inbox,
            read_only=False,
            destructive=False,
            idempotent=False,
        ),
        Tool(
            "update_progress",
            "Update progress table",
            "Rebuild the project progress table in Start Here.md from the checklists in 10 Projects/. "
            "Defaults to a preview; pass apply=true only after the user agrees.",
            _schema(
                {
                    "apply": {
                        "type": "boolean",
                        "default": False,
                        "description": "Write the table. Leave false to preview.",
                    }
                }
            ),
            _tool_update_progress,
            read_only=False,
            destructive=True,
            idempotent=True,
        ),
    ]


# --------------------------------------------------------------------------- client config snippets

CLIENT_CONFIGS: dict[str, tuple[str, str]] = {
    "claude": ("Claude Code", "run this once in a terminal"),
    "codex": ("Codex", "add to ~/.codex/config.toml"),
    "cursor": ("Cursor", "merge into ~/.cursor/mcp.json"),
    "gemini": ("Gemini CLI", "merge into ~/.gemini/settings.json"),
    "antigravity": ("Antigravity", "merge into ~/.gemini/antigravity/mcp_config.json"),
    "vscode": ("VS Code", "merge into .vscode/mcp.json (or your user mcp.json)"),
}


def server_command(vault: Path, *, read_only: bool = False) -> tuple[str, list[str]]:
    """Absolute launch command, so GUI apps without your shell PATH can still start the server."""
    tail = ["--vault", str(vault.expanduser().resolve()), "mcp"] + (["--read-only"] if read_only else [])
    exe = shutil.which("notehelm")
    if exe:
        return str(Path(exe).resolve()) if Path(exe).is_symlink() else exe, tail
    return sys.executable, ["-m", "notehelm", *tail]


def render_client_config(client: str, vault: Path, *, read_only: bool = False) -> str:
    if client not in CLIENT_CONFIGS:
        raise ValueError(f"Unknown client: {client}. Choose from: {', '.join(CLIENT_CONFIGS)}.")
    command, args = server_command(vault, read_only=read_only)
    if client == "claude":
        return " ".join(shlex.quote(part) for part in ["claude", "mcp", "add", "--scope", "user", "notehelm", "--", command, *args])
    if client == "codex":
        return "\n".join(
            [
                "[mcp_servers.notehelm]",
                f"command = {json.dumps(command)}",
                "args = [" + ", ".join(json.dumps(a) for a in args) + "]",
            ]
        )
    entry: dict[str, Any] = {"command": command, "args": args}
    if client == "vscode":
        return json.dumps({"servers": {"notehelm": {"type": "stdio", **entry}}}, indent=2)
    return json.dumps({"mcpServers": {"notehelm": entry}}, indent=2)


# --------------------------------------------------------------------------- server


def _error(req_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}


def _dump(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


class McpServer:
    def __init__(self, vault: Path, *, read_only: bool = False, log: TextIO | None = None) -> None:
        self.vault = vault.expanduser().resolve()
        self.read_only = read_only
        self.log_stream = log if log is not None else sys.stderr
        self.protocol_version = LATEST_PROTOCOL_VERSION
        self.initialized = False
        self.client_name = ""
        self.tools: dict[str, Tool] = {tool.name: tool for tool in build_tools()}

    # ---- helpers

    def log(self, message: str) -> None:
        print(f"[notehelm mcp] {message}", file=self.log_stream, flush=True)

    def visible_tools(self) -> list[Tool]:
        return [tool for tool in self.tools.values() if tool.read_only or not self.read_only]

    def instructions(self) -> str:
        parts = [
            f"NoteHelm gives you access to the user's local Obsidian second brain ('{self.vault.name}').",
            "- Search before you answer, and cite the note path (and source date when shown) for every fact.",
            "- Keep confirmed facts, proposals, and missing information separate. "
            "If a search finds nothing, say it was not found.",
            "- Never put secrets (tokens, passwords, keys, bank details) into notes.",
            "- Do not move, merge, or delete notes. NoteHelm never commits or pushes over MCP; "
            "the user backs up with `notehelm backup`.",
            "- This server is read-only: you can search and read, but not save notes."
            if self.read_only
            else "- Only save to the inbox when the user asks, and preview progress changes before applying them.",
        ]
        agents_md = self.vault / "AGENTS.md"
        if agents_md.is_file():
            try:
                rules = agents_md.read_text(encoding="utf-8").strip()
            except OSError:
                rules = ""
            if rules:
                if len(rules) > MAX_AGENTS_CHARS:
                    rules = rules[:MAX_AGENTS_CHARS].rstrip() + "\n..."
                parts.extend(["", "The vault's own AGENTS.md rules follow and take priority:", "", rules])
        return "\n".join(parts)

    def _tool_error(self, message: str) -> dict[str, Any]:
        return {"content": [{"type": "text", "text": message}], "isError": True}

    # ---- protocol

    def _initialize(self, params: dict[str, Any]) -> dict[str, Any]:
        requested = params.get("protocolVersion")
        self.protocol_version = requested if requested in SUPPORTED_PROTOCOL_VERSIONS else LATEST_PROTOCOL_VERSION
        client = params.get("clientInfo") if isinstance(params.get("clientInfo"), dict) else {}
        self.client_name = str(client.get("name") or "")
        self.log(f"client {self.client_name or 'unknown'} connected (protocol {self.protocol_version})")
        return {
            "protocolVersion": self.protocol_version,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "notehelm", "title": "NoteHelm", "version": __version__},
            "instructions": self.instructions(),
        }

    def _call_tool(self, params: dict[str, Any]) -> dict[str, Any]:
        name = params.get("name")
        if not isinstance(name, str) or name not in self.tools:
            raise RpcError(INVALID_PARAMS, f"Unknown tool: {name}")
        tool = self.tools[name]
        if tool not in self.visible_tools():
            return self._tool_error(f"{name} is disabled because the server runs with --read-only.")
        args = params.get("arguments")
        if args is None:
            args = {}
        if not isinstance(args, dict):
            return self._tool_error("Tool arguments must be a JSON object.")
        try:
            # Keep stdout clean for the protocol even if something prints by accident.
            with contextlib.redirect_stdout(self.log_stream):
                result = tool.handler(self, args)
        except ToolError as exc:
            return self._tool_error(str(exc))
        except Exception as exc:  # noqa: BLE001
            self.log(f"tool {name} crashed:\n{traceback.format_exc()}")
            return self._tool_error(f"{name} failed: {exc}")
        payload: dict[str, Any] = {"content": [{"type": "text", "text": result.text}], "isError": False}
        if result.data is not None and self.protocol_version >= STRUCTURED_CONTENT_SINCE:
            payload["structuredContent"] = result.data
        return payload

    def _handle_notification(self, method: str) -> None:
        if method == "notifications/initialized":
            self.initialized = True

    def _handle_one(self, msg: Any) -> dict[str, Any] | None:
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
            req_id = msg.get("id") if isinstance(msg, dict) else None
            return _error(req_id, INVALID_REQUEST, "Invalid Request")
        if "method" not in msg:
            return None  # a response to something we never asked; ignore it
        method = msg.get("method")
        has_id = "id" in msg
        req_id = msg.get("id")
        if not isinstance(method, str):
            return _error(req_id, INVALID_REQUEST, "Invalid Request") if has_id else None
        if not has_id:
            self._handle_notification(method)
            return None

        params = msg.get("params")
        if params is None:
            params = {}
        if not isinstance(params, dict):
            return _error(req_id, INVALID_PARAMS, "params must be an object")

        try:
            if method == "initialize":
                result = self._initialize(params)
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": [tool.describe() for tool in self.visible_tools()]}
            elif method == "tools/call":
                result = self._call_tool(params)
            else:
                return _error(req_id, METHOD_NOT_FOUND, f"Method not found: {method}")
        except RpcError as exc:
            return _error(req_id, exc.code, exc.message)
        except Exception:  # noqa: BLE001
            self.log(f"internal error on {method}:\n{traceback.format_exc()}")
            return _error(req_id, INTERNAL_ERROR, "Internal error")
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    def handle(self, msg: Any) -> dict[str, Any] | list[dict[str, Any]] | None:
        if isinstance(msg, list):
            if not msg:
                return _error(None, INVALID_REQUEST, "Invalid Request")
            replies = [reply for reply in (self._handle_one(item) for item in msg) if reply is not None]
            return replies or None
        return self._handle_one(msg)

    def handle_line(self, line: str) -> str | None:
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            return _dump(_error(None, PARSE_ERROR, "Parse error"))
        reply = self.handle(msg)
        return None if reply is None else _dump(reply)

    def serve(self, instream: TextIO, outstream: TextIO) -> int:
        self.log(f"serving {self.vault} on stdio ({'read-only' if self.read_only else 'read + inbox capture'})")
        if not (self.vault / "AGENTS.md").is_file():
            self.log("warning: no AGENTS.md in this folder; is --vault pointing at your second brain?")
        while True:
            raw = instream.readline()
            if not raw:
                break
            line = raw.strip()
            if not line:
                continue
            reply = self.handle_line(line)
            if reply is not None:
                outstream.write(reply + "\n")
                outstream.flush()
        self.log("client disconnected")
        return 0
