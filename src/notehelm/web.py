"""Local web dashboard server and vault snapshot builder (`notehelm serve`)."""

from __future__ import annotations

import json
import re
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
from .progress import scan_projects
from .status import collect_status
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
    for name in ("Status", "Date", "Project", "Replaces", "Origin", "Source date", "Captured")
}


def _field(text: str, name: str) -> str:
    match = FIELD_PATTERNS[name].search(text)
    return match.group(1).strip() if match else ""


def _redact_secrets(text: str) -> str:
    cleaned = text
    for _, pattern in SECRET_PATTERNS:
        cleaned = pattern.sub(lambda m: _redact(m.group(0)), cleaned)
    return cleaned


def _first_excerpt(text: str, *, max_len: int = 180) -> str:
    in_code = False
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code or not line:
            continue
        if line.startswith("#") or line.startswith("**") or line.startswith("---"):
            continue
        cleaned = _redact_secrets(line.lstrip("> -*").strip())
        if cleaned:
            return cleaned if len(cleaned) <= max_len else cleaned[: max_len - 3].rstrip() + "..."
    return ""


def _folder_group(rel_path: str) -> str:
    parts = Path(rel_path).parts
    if len(parts) <= 1:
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
        rows.append(
            {
                "path": rel,
                "title": extract_title(path, text).removeprefix("Decision:").strip(),
                "status": raw_status,
                "date": _field(text, "Date") or extract_date_hint(text) or "unknown",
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
        except OSError:
            continue
        rows.append(
            {
                "path": rel,
                "stem": path.stem,
                "title": extract_title(path, text),
                "folder": _folder_group(rel),
                "source_date": extract_date_hint(text) or "",
                "excerpt": _first_excerpt(text, max_len=140),
            }
        )
    return rows


def build_vault_graph(vault: Path) -> dict[str, Any]:
    """Build wiki-link graph nodes and edges across safe Markdown notes."""
    files = _safe_note_files(vault)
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
        except OSError:
            text = ""
        nodes_by_id[rel] = {
            "id": rel,
            "label": extract_title(path, text).removeprefix("Decision:").removeprefix("Runbook:").strip() or path.stem,
            "path": rel,
            "folder": _folder_group(rel),
            "in_degree": 0,
            "out_degree": 0,
            "missing": False,
        }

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
                        "label": raw_target,
                        "path": None,
                        "folder": "Missing",
                        "in_degree": 0,
                        "out_degree": 0,
                        "missing": True,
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


def serve_vault(
    vault: Path,
    *,
    host: str = "127.0.0.1",
    port: int = 8787,
    open_browser: bool = False,
    check_remote: bool = False,
) -> int:
    """Run the local read-only web dashboard until Ctrl+C."""
    vault = vault.expanduser().resolve()
    if not vault.is_dir():
        print(f"Vault directory does not exist: {vault}")
        return 1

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
