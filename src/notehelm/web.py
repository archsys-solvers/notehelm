"""Local web dashboard server and vault snapshot builder (`notehelm serve`)."""

from __future__ import annotations

import json
import re
import tempfile
import threading
import webbrowser
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from . import __version__
from .agents import sync_agent_files
from .doctor import SECRET_PATTERNS, _redact, is_sensitive_path, run_doctor
from .progress import scan_projects, sync_start_here_progress
from .status import collect_status
from .templates import (
    AGENTS_MD,
    CLAUDE_MD,
    CURSOR_RULE_MDC,
    DECISION_TEMPLATE,
    DEFAULT_FOLDERS,
    GEMINI_MD,
    GITIGNORE,
    PROJECT_HUB_TEMPLATE,
    SOURCE_NOTE_TEMPLATE,
    render_organisation,
    render_start_here,
)
from .vault import (
    build_note_index,
    extract_date_hint,
    extract_title,
    extract_wikilinks,
    iter_markdown_files,
)

MAX_NOTE_BYTES = 256 * 1024

FIELD_PATTERNS: dict[str, re.Pattern[str]] = {
    name: re.compile(rf"^\*\*{name}:\*\*\s*(.+)$", re.MULTILINE)
    for name in ("Objective", "Status", "Date", "Project", "Replaces", "Origin", "Source date", "Captured")
}


def _field(text: str, name: str) -> str:
    match = FIELD_PATTERNS[name].search(text)
    return match.group(1).strip() if match else ""


def _redact_secrets(text: str) -> str:
    cleaned = text
    for _, pattern in SECRET_PATTERNS:
        cleaned = pattern.sub(lambda m: _redact(m.group(0)), cleaned)
    return cleaned


BADGE_LINK_RE = re.compile(r"\[!\[[^\]]*\]\([^)\n]*\)\]\([^)\n]*\)")
IMAGE_MD_RE = re.compile(r"!\[[^\]]*\]\([^)\n]*\)")
EXT_LINK_MD_RE = re.compile(r"\[([^\]]+)\]\((?:https?|mailto):[^)\s]+\)")
HTML_TAG_RE = re.compile(r"<[^>]+>")
CHECKBOX_LINE_RE = re.compile(r"^[-*]\s+\[[ xX]\]\s+")


def _clean_excerpt_line(raw: str) -> str:
    text = BADGE_LINK_RE.sub("", raw)
    text = IMAGE_MD_RE.sub("", text)
    text = HTML_TAG_RE.sub("", text)
    text = EXT_LINK_MD_RE.sub(r"\1", text)
    text = re.sub(r"\[\s*\]\([^)\n]*\)", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return _redact_secrets(text)


def _truncate_clean(text: str, max_len: int) -> str:
    if len(text) <= max_len:
        return text
    cut = text[: max_len - 3].rstrip()
    # Avoid leaving an unclosed [[wiki-link]] or `code` token at the tail
    open_wl = cut.rfind("[[")
    if open_wl != -1 and "]]" not in cut[open_wl:]:
        cut = cut[:open_wl].rstrip()
    if cut.count("`") % 2 == 1:
        last_tick = cut.rfind("`")
        if last_tick > 0:
            cut = cut[:last_tick].rstrip()
    return (cut or text[: max_len - 3].rstrip()) + "..."


def _first_excerpt(text: str, *, max_len: int = 180) -> str:
    objective = _clean_excerpt_line(_field(text, "Objective"))
    if objective:
        return _truncate_clean(objective, max_len)

    in_code = False
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not line:
            continue
        if (
            line.startswith("#")
            or line.startswith("**")
            or line.startswith("---")
            or line.startswith("|")
            or CHECKBOX_LINE_RE.match(line)
        ):
            continue
        cleaned = _clean_excerpt_line(line.lstrip("> -*").strip())
        if cleaned:
            return _truncate_clean(cleaned, max_len)
    return ""


def _folder_group(rel_path: str) -> str:
    parts = Path(rel_path).parts
    if len(parts) <= 1:
        if Path(rel_path).name in {"AGENTS.md", "CLAUDE.md", "GEMINI.md"}:
            return "Agents"
        return "Root"
    top = parts[0]
    mapping = {
        "00 Inbox": "Inbox",
        "10 Projects": "Projects",
        "20 Learning": "Learning",
        "30 Decisions": "Decisions",
        "40 Runbooks": "Runbooks",
        "50 Sources": "Sources",
        "90 Archive": "Archive",
        "Templates": "Templates",
    }
    return mapping.get(top, top)


def _safe_note_files(vault: Path) -> list[Path]:
    result: list[Path] = []
    for path in iter_markdown_files(vault, include_templates=False):
        rel = path.relative_to(vault).as_posix()
        if is_sensitive_path(rel):
            continue
        result.append(path)
    return result


def resolve_safe_note(vault: Path, raw_path: str) -> Path | None:
    """Resolve a vault-relative note path or stem, refusing hidden/sensitive/outside paths."""
    vault = vault.expanduser().resolve()
    cleaned = raw_path.strip().replace("\\", "/")
    if not cleaned:
        return None
    if Path(cleaned).is_absolute() or re.match(r"^[A-Za-z]:/", cleaned):
        return None

    rel_candidate = cleaned if cleaned.lower().endswith(".md") else f"{cleaned}.md"
    target = (vault / rel_candidate).resolve()
    try:
        target.relative_to(vault)
    except ValueError:
        return None

    if not target.is_file():
        if "/" in cleaned:
            return None
        hit = build_note_index(vault).get(Path(rel_candidate).stem.casefold())
        if hit is None:
            return None
        target = hit.resolve()
        try:
            target.relative_to(vault)
        except ValueError:
            return None

    rel = target.relative_to(vault)
    if any(part.startswith(".") for part in rel.parts):
        return None
    if is_sensitive_path(rel.as_posix()):
        return None
    try:
        if target.stat().st_size > MAX_NOTE_BYTES:
            return None
    except OSError:
        return None
    return target


def read_safe_note(vault: Path, raw_path: str) -> dict[str, Any] | None:
    """Read one safe Markdown note along with its outgoing wiki-links and backlinks."""
    vault = vault.expanduser().resolve()
    target = resolve_safe_note(vault, raw_path)
    if target is None:
        return None
    try:
        text = target.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None

    rel = target.relative_to(vault).as_posix()
    stem_low = target.stem.casefold()
    index = {p.stem.casefold(): p.relative_to(vault).as_posix() for p in _safe_note_files(vault)}

    links: list[dict[str, Any]] = []
    seen_targets: set[str] = set()
    for link_target in extract_wikilinks(text):
        key = link_target.casefold()
        if key in seen_targets:
            continue
        seen_targets.add(key)
        resolved_path = index.get(key)
        links.append(
            {
                "target": link_target,
                "path": resolved_path,
                "exists": resolved_path is not None,
            }
        )

    backlinks: list[dict[str, str]] = []
    for other in _safe_note_files(vault):
        other_rel = other.relative_to(vault).as_posix()
        if other_rel == rel:
            continue
        try:
            other_text = other.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if any(t.casefold() == stem_low for t in extract_wikilinks(other_text)):
            backlinks.append({"path": other_rel, "title": extract_title(other, other_text)})

    return {
        "path": rel,
        "title": extract_title(target, text),
        "folder": _folder_group(rel),
        "source_date": extract_date_hint(text),
        "content": text,
        "links": links,
        "backlinks": backlinks,
    }


def _date_ts(raw: str) -> float:
    """Parse dates like '18 Dec 2026' into a sortable timestamp (0 when unknown)."""
    cleaned = (raw or "").strip().split(",")[0].strip()
    for fmt in ("%d %b %Y", "%d %B %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(cleaned, fmt).replace(tzinfo=timezone.utc).timestamp()
        except ValueError:
            continue
    return 0.0


def _scan_decisions(vault: Path) -> list[dict[str, Any]]:
    decisions_dir = vault / "30 Decisions"
    if not decisions_dir.is_dir():
        return []
    rows: list[dict[str, Any]] = []
    for path in sorted(decisions_dir.glob("*.md"), key=lambda p: p.name.lower()):
        rel = path.relative_to(vault).as_posix()
        if is_sensitive_path(rel):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        raw_status = (_field(text, "Status") or "recorded").lower()
        project_raw = _field(text, "Project")
        project_links = extract_wikilinks(project_raw)
        project = project_links[0] if project_links else project_raw.strip("[] ")
        date_label = _field(text, "Date") or extract_date_hint(text) or "unknown"
        rows.append(
            {
                "path": rel,
                "title": extract_title(path, text).removeprefix("Decision:").strip(),
                "status": raw_status,
                "date": date_label,
                "date_ts": _date_ts(date_label),
                "project": project,
                "replaces": _field(text, "Replaces"),
                "excerpt": _first_excerpt(text),
            }
        )
    # Sort confirmed/proposed before replaced, keeping stable alphabetical order inside groups
    order = {"confirmed": 0, "proposed": 1, "recorded": 2, "replaced": 3}
    rows.sort(key=lambda r: (order.get(str(r["status"]), 2), str(r["title"]).lower()))
    return rows


def _scan_inbox(vault: Path) -> list[dict[str, Any]]:
    inbox_dir = vault / "00 Inbox"
    if not inbox_dir.is_dir():
        return []
    rows: list[dict[str, Any]] = []
    for path in sorted(inbox_dir.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True):
        rel = path.relative_to(vault).as_posix()
        if is_sensitive_path(rel):
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rows.append(
            {
                "path": rel,
                "title": extract_title(path, text),
                "origin": _field(text, "Origin") or "manual capture",
                "source_date": _field(text, "Source date") or "unknown",
                "captured": _field(text, "Captured") or "unknown",
                "excerpt": _first_excerpt(text),
            }
        )
    return rows


def _scan_notes_catalog(vault: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in _safe_note_files(vault):
        rel = path.relative_to(vault).as_posix()
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
            mtime = path.stat().st_mtime
        except OSError:
            continue
        rows.append(
            {
                "path": rel,
                "stem": path.stem,
                "title": extract_title(path, text),
                "folder": _folder_group(rel),
                "source_date": extract_date_hint(text) or "",
                "modified": datetime.fromtimestamp(mtime, timezone.utc).strftime("%d %b %Y"),
                "modified_ts": mtime,
                "excerpt": _first_excerpt(text, max_len=140),
            }
        )
    return rows


def build_vault_graph(vault: Path) -> dict[str, Any]:
    """Build wiki-link graph nodes and edges across safe Markdown notes."""
    files = _safe_note_files(vault)
    projects_by_rel = {p.rel_path: p for p in scan_projects(vault)}
    template_stems = {
        p.stem.casefold()
        for p in iter_markdown_files(vault, include_templates=True)
        if "Templates" in p.relative_to(vault).parts
    }
    stem_to_rel: dict[str, str] = {}
    nodes_by_id: dict[str, dict[str, Any]] = {}

    for path in files:
        rel = path.relative_to(vault).as_posix()
        stem_to_rel.setdefault(path.stem.casefold(), rel)
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
            mtime = path.stat().st_mtime
        except OSError:
            text = ""
            mtime = 0.0
        folder = _folder_group(rel)
        proj = projects_by_rel.get(rel)
        raw_status = ""
        if proj is not None:
            raw_status = proj.status
        elif folder == "Decisions":
            raw_status = (_field(text, "Status") or "recorded").lower()
        node_entry: dict[str, Any] = {
            "id": rel,
            "label": _redact_secrets(
                extract_title(path, text).removeprefix("Decision:").removeprefix("Runbook:").strip() or path.stem
            ),
            "path": rel,
            "folder": folder,
            "in_degree": 0,
            "out_degree": 0,
            "missing": False,
            "status": _redact_secrets(raw_status),
            "excerpt": _first_excerpt(text, max_len=140),
            "modified": datetime.fromtimestamp(mtime, timezone.utc).strftime("%d %b %Y") if mtime > 0 else "",
        }
        if proj is not None:
            node_entry["done"] = proj.done
            node_entry["total"] = proj.total
            node_entry["percent"] = round(proj.percent, 1)
        nodes_by_id[rel] = node_entry

    edges: list[dict[str, Any]] = []
    seen_edges: set[tuple[str, str]] = set()

    for path in files:
        src = path.relative_to(vault).as_posix()
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for raw_target in extract_wikilinks(text):
            key = raw_target.casefold()
            dst = stem_to_rel.get(key)
            broken = False
            if dst is None:
                if key in template_stems:
                    continue
                broken = True
                dst = f"missing:{key}"
                if dst not in nodes_by_id:
                    nodes_by_id[dst] = {
                        "id": dst,
                        "label": _redact_secrets(raw_target),
                        "path": None,
                        "folder": "Missing",
                        "in_degree": 0,
                        "out_degree": 0,
                        "missing": True,
                        "status": "missing",
                        "excerpt": "",
                        "modified": "",
                    }
            if dst == src or (src, dst) in seen_edges:
                continue
            seen_edges.add((src, dst))
            nodes_by_id[src]["out_degree"] += 1
            nodes_by_id[dst]["in_degree"] += 1
            edges.append({"source": src, "target": dst, "broken": broken})

    nodes = sorted(
        nodes_by_id.values(),
        key=lambda n: (n["missing"], -(n["in_degree"] + n["out_degree"]), str(n["label"]).lower()),
    )
    return {"nodes": nodes, "edges": edges}


def build_vault_snapshot(vault: Path, *, check_remote: bool = False) -> dict[str, Any]:
    """Build a read-only JSON snapshot of the vault for the local web dashboard."""
    vault = vault.expanduser().resolve()
    status = collect_status(vault, check_remote=check_remote)
    doctor = run_doctor(vault, check_remote=check_remote)
    agents = sync_agent_files(vault, check=True)
    projects = [p.to_dict() for p in scan_projects(vault)]
    decisions = _scan_decisions(vault)
    inbox = _scan_inbox(vault)
    notes = _scan_notes_catalog(vault)
    graph = build_vault_graph(vault)

    node_lookup = {str(n["id"]): n for n in graph["nodes"]}
    neighbors_by_id: dict[str, set[str]] = {}
    for edge in graph["edges"]:
        src_id, dst_id = str(edge["source"]), str(edge["target"])
        neighbors_by_id.setdefault(src_id, set()).add(dst_id)
        neighbors_by_id.setdefault(dst_id, set()).add(src_id)

    for proj in projects:
        rel_path = str(proj["path"])
        hub_file = vault / rel_path
        objective = ""
        if hub_file.is_file():
            try:
                objective = _redact_secrets(_field(hub_file.read_text(encoding="utf-8", errors="replace"), "Objective"))
            except OSError:
                objective = ""
        neigh_ids = neighbors_by_id.get(rel_path, set())
        proj_name_low = str(proj["name"]).casefold()
        dec_paths = {
            str(d["path"])
            for d in decisions
            if str(d.get("project", "")).casefold() == proj_name_low
        } | {nid for nid in neigh_ids if (node_lookup.get(nid) or {}).get("folder") == "Decisions"}
        runbook_paths = {nid for nid in neigh_ids if (node_lookup.get(nid) or {}).get("folder") == "Runbooks"}
        gnode = node_lookup.get(rel_path) or {}
        proj["objective"] = objective
        proj["decision_count"] = len(dec_paths)
        proj["runbook_count"] = len(runbook_paths)
        proj["link_count"] = int(gnode.get("in_degree", 0)) + int(gnode.get("out_degree", 0))

    folder_counts: dict[str, int] = {}
    for entry in notes:
        f_name = str(entry["folder"])
        folder_counts[f_name] = folder_counts.get(f_name, 0) + 1

    done_total = sum(int(p["done"]) for p in projects)
    all_total = sum(int(p["total"]) for p in projects)

    return {
        "version": __version__,
        "generated_at": datetime.now(timezone.utc).strftime("%d %b %Y, %H:%M UTC"),
        "vault_name": vault.name,
        "summary": {
            "note_count": len(notes),
            "project_count": len(projects),
            "decision_count": len(decisions),
            "inbox_count": len(inbox),
            "edge_count": len(graph["edges"]),
            "milestones_done": done_total,
            "milestones_total": all_total,
            "healthy": doctor.ok,
            "broken_links": len(doctor.broken_links),
            "secret_findings": len(doctor.secret_findings),
            "branch": status.branch,
            "head": status.head,
            "upstream": status.upstream,
            "ahead": status.ahead,
            "behind": status.behind,
            "uncommitted": status.uncommitted,
            "agents_in_sync": status.agents_in_sync,
            "agents_total": status.agents_total,
            "folder_counts": folder_counts,
        },
        "projects": projects,
        "decisions": decisions,
        "inbox": inbox,
        "notes": notes,
        "graph": graph,
        "doctor": doctor.to_dict(),
        "agents": agents.to_dict(),
    }


def make_handler(vault: Path, *, check_remote: bool = False) -> type[BaseHTTPRequestHandler]:
    from .web_ui import render_dashboard_html

    resolved_vault = vault.expanduser().resolve()
    html_bytes = render_dashboard_html(static_mode=False).encode("utf-8")

    class NoteHelmHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: object) -> None:  # noqa: A002
            return

        def _send(self, status: HTTPStatus, body: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cache-Control", "no-store")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                "img-src 'self' data:; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'",
            )
            self.end_headers()
            self.wfile.write(body)

        def _send_json(self, status: HTTPStatus, payload: dict[str, Any]) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self._send(status, body, "application/json; charset=utf-8")

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path in ("/", "/index.html"):
                self._send(HTTPStatus.OK, html_bytes, "text/html; charset=utf-8")
                return

            if parsed.path == "/api/vault":
                snapshot = build_vault_snapshot(resolved_vault, check_remote=check_remote)
                self._send_json(HTTPStatus.OK, snapshot)
                return

            if parsed.path == "/api/note":
                params = parse_qs(parsed.query)
                raw_path = (params.get("path") or [""])[0]
                if not raw_path.strip():
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Missing path parameter."})
                    return
                note = read_safe_note(resolved_vault, raw_path)
                if note is None:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Note not found or not accessible."})
                    return
                self._send_json(HTTPStatus.OK, note)
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found."})

    return NoteHelmHandler


def create_server(
    vault: Path,
    *,
    host: str = "127.0.0.1",
    port: int = 8787,
    check_remote: bool = False,
) -> ThreadingHTTPServer:
    """Create a configured local NoteHelm HTTP server (supports port=0 for tests)."""
    handler = make_handler(vault, check_remote=check_remote)
    return ThreadingHTTPServer((host, port), handler)


def create_demo_vault(base_dir: Path) -> Path:
    """Populate a clean, self-contained synthetic sample vault for public demos."""
    vault = base_dir / "NoteHelmDemo"
    vault.mkdir(parents=True, exist_ok=True)
    for folder in DEFAULT_FOLDERS:
        (vault / folder).mkdir(parents=True, exist_ok=True)

    today = "18 Dec 2026"
    files: dict[Path, str] = {
        vault / ".gitignore": GITIGNORE,
        vault / "AGENTS.md": AGENTS_MD,
        vault / "CLAUDE.md": CLAUDE_MD,
        vault / "GEMINI.md": GEMINI_MD,
        vault / ".cursor" / "rules" / "second-brain.mdc": CURSOR_RULE_MDC,
        vault / "Organisation.md": render_organisation("NoteHelm"),
        vault / "Start Here.md": render_start_here("NoteHelm", today),
        vault / "Templates" / "Project hub.md": PROJECT_HUB_TEMPLATE,
        vault / "Templates" / "Decision.md": DECISION_TEMPLATE,
        vault / "Templates" / "Source note.md": SOURCE_NOTE_TEMPLATE,
        vault / "10 Projects" / "NoteHelm.md": (
            "# NoteHelm\n\n"
            "**Objective:** Local Obsidian + Git toolkit for coding agents.\n"
            "**Status:** active\n"
            "**Progress:** `14 / 22` (63.6%)\n"
            "**Next step:** Publish PyPI and npm packages\n\n"
            "## Plan & Progress\n"
            "- [x] Core CLI commands (`init`, `capture`, `search`, `context`, `doctor`, `progress`)\n"
            "- [x] Safe Git backup with secret scan and private remote verification\n"
            "- [x] Local MCP stdio server and multi-agent sync\n"
            "- [x] Local web dashboard with knowledge graph and doctor panel\n"
            "- [ ] Multi-arch builds and package release\n\n"
            "## Confirmed decisions\n"
            "- [[Use plain Markdown over a database]]\n"
            "- [[Keep backup repo private]]\n\n"
            "## Runbooks\n"
            "- [[Daily vault check]]\n"
        ),
        vault / "10 Projects" / "Home Lab Cluster.md": (
            "# Home Lab Cluster\n\n"
            "**Objective:** Build a reproducible 4-node Linux compute lab.\n"
            "**Status:** active\n"
            "**Progress:** `12 / 20` (60%)\n"
            "**Next step:** Enable VLAN 60 jumbo frames and test Slurm queues\n\n"
            "## Plan & Progress\n"
            "- [x] Provision management node\n"
            "- [x] Configure automated PXE boot\n"
            "- [ ] Benchmark MPI ring over 10GbE\n\n"
            "## Confirmed decisions\n"
            "- [[Use Slurm for lab jobs]]\n\n"
            "## Runbooks\n"
            "- [[Backup notes safely]]\n"
        ),
        vault / "10 Projects" / "Systems Reading.md": (
            "# Systems Reading\n\n"
            "**Objective:** Study database internals, distributed consensus, and Linux networking.\n"
            "**Status:** active\n"
            "**Progress:** `6 / 8` (75%)\n"
            "**Next step:** Summarize Raft log compaction notes\n\n"
            "## Plan & Progress\n"
            "- [x] Storage engines and B-trees\n"
            "- [x] Write-ahead logging\n"
            "- [x] Virtual memory and page cache\n"
            "- [ ] Distributed snapshots\n\n"
            "## Confirmed decisions\n"
            "- [[Use plain Markdown over a database]]\n\n"
            "## Reading & Sources\n"
            "- [[Raft log compaction]]\n"
            "- [[Storage engine trade-offs]]\n"
        ),
        vault / "20 Learning" / "Raft log compaction.md": (
            "# Raft log compaction\n\n"
            "**Source date:** 17 Dec 2026\n\n"
            "Snapshots replace committed log prefixes so replicas recover state without replaying every entry. "
            "Tracked under [[Systems Reading]].\n"
        ),
        vault / "50 Sources" / "Storage engine trade-offs.md": (
            "# Source: Storage engine trade-offs\n\n"
            "**Source date:** 13 Dec 2026\n\n"
            "Comparison of LSM-trees and page-oriented B-trees for write amplification and point reads. "
            "Referenced by [[Systems Reading]] and [[Use plain Markdown over a database]].\n"
        ),
        vault / "30 Decisions" / "Use plain Markdown over a database.md": (
            "# Decision: Use plain Markdown over a database\n\n"
            "**Status:** confirmed\n"
            "**Date:** 14 Dec 2026\n"
            "**Project:** [[NoteHelm]]\n\n"
            "## Decision\n"
            "Keep every note as plain Markdown in Git with zero background database.\n\n"
            "## Reason\n"
            "- Portable across Obsidian, editors, Git, and every AI coding agent.\n"
        ),
        vault / "30 Decisions" / "Keep backup repo private.md": (
            "# Decision: Keep backup repo private\n\n"
            "**Status:** confirmed\n"
            "**Date:** 15 Dec 2026\n"
            "**Project:** [[NoteHelm]]\n\n"
            "## Decision\n"
            "Block backup pushes automatically if the GitHub remote visibility is not PRIVATE.\n\n"
            "## Reason\n"
            "- Personal notes and drafts should never accidentally push to a public repository.\n"
        ),
        vault / "30 Decisions" / "Use Slurm for lab jobs.md": (
            "# Decision: Use Slurm for lab jobs\n\n"
            "**Status:** proposed\n"
            "**Date:** 16 Dec 2026\n"
            "**Project:** [[Home Lab Cluster]]\n\n"
            "## Decision\n"
            "Use Slurm for multi-node job scheduling across compute nodes.\n\n"
            "## Reason\n"
            "- Standard HPC scheduler with straightforward cgroup isolation.\n"
        ),
        vault / "40 Runbooks" / "Daily vault check.md": (
            "# Runbook: Daily vault check\n\n"
            "## Steps\n"
            "```bash\n"
            "notehelm status\n"
            "notehelm doctor --check-remote\n"
            "```\n\n"
            "Related: [[NoteHelm]] and [[Backup notes safely]].\n"
        ),
        vault / "40 Runbooks" / "Backup notes safely.md": (
            "# Runbook: Backup notes safely\n\n"
            "## Steps\n"
            "```bash\n"
            "notehelm backup\n"
            "notehelm backup --commit --push -m \"update notes\"\n"
            "```\n\n"
            "Related: [[Keep backup repo private]].\n"
        ),
        vault / "00 Inbox" / "Check VLAN MTU settings.md": (
            "# Check VLAN MTU settings\n\n"
            "**Origin:** Lab notes\n"
            "**Source date:** 18 Dec 2026\n"
            "**Captured:** 18 Dec 2026, 09:15 UTC\n\n"
            "## Content\n"
            "Verify MTU 9000 end-to-end on [[Home Lab Cluster]] before running MPI tests.\n"
        ),
        vault / "00 Inbox" / "Try local MCP in read-only mode.md": (
            "# Try local MCP in read-only mode\n\n"
            "**Origin:** CLI session\n"
            "**Source date:** 18 Dec 2026\n"
            "**Captured:** 18 Dec 2026, 14:20 UTC\n\n"
            "## Content\n"
            "Test `notehelm mcp --read-only` across Claude Code and Codex for [[NoteHelm]].\n"
        ),
    }
    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    sync_start_here_progress(vault)
    return vault


def export_static_site(
    vault: Path,
    out_dir: Path,
    *,
    check_remote: bool = False,
) -> Path:
    """Export a self-contained static HTML dashboard (index.html + .nojekyll) with secrets redacted."""
    from .web_ui import render_dashboard_html

    vault = vault.expanduser().resolve()
    out_dir = out_dir.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    snapshot = build_vault_snapshot(vault, check_remote=check_remote)
    note_bodies: dict[str, dict[str, Any]] = {}
    for entry in snapshot["notes"]:
        rel = str(entry["path"])
        note = read_safe_note(vault, rel)
        if note is not None:
            note["content"] = _redact_secrets(str(note["content"]))
            note_bodies[rel] = note

    html = render_dashboard_html(
        static_mode=True,
        static_payload={"snapshot": snapshot, "note_bodies": note_bodies},
    )
    index_path = out_dir / "index.html"
    index_path.write_text(html, encoding="utf-8")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")
    return index_path


def serve_vault(
    vault: Path,
    *,
    host: str = "127.0.0.1",
    port: int = 8787,
    open_browser: bool = False,
    check_remote: bool = False,
    export_dir: Path | None = None,
    demo: bool = False,
) -> int:
    """Run the local read-only web dashboard, or export a static HTML site."""
    if demo:
        with tempfile.TemporaryDirectory() as tmp:
            demo_vault = create_demo_vault(Path(tmp))
            return serve_vault(
                demo_vault,
                host=host,
                port=port,
                open_browser=open_browser,
                check_remote=False,
                export_dir=export_dir,
                demo=False,
            )

    vault = vault.expanduser().resolve()
    if not vault.is_dir():
        print(f"Vault directory does not exist: {vault}")
        return 1

    if export_dir is not None:
        index_path = export_static_site(vault, export_dir, check_remote=check_remote)
        print(f"Exported static NoteHelm dashboard to {index_path}")
        return 0

    server = create_server(vault, host=host, port=port, check_remote=check_remote)
    actual_host, actual_port = server.server_address[:2]
    url = f"http://{actual_host}:{actual_port}"
    print(f"NoteHelm dashboard serving {vault}")
    print(f"Open {url} (read-only local server, press Ctrl+C to stop)")

    if open_browser:
        threading.Timer(0.25, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped NoteHelm server.")
    finally:
        server.server_close()
    return 0
