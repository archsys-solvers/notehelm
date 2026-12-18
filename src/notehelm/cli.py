"""Command-line interface for NoteHelm (core v0.1 commands)."""

from __future__ import annotations

import argparse
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from . import __version__
from .doctor import format_doctor_report, run_doctor
from .progress import format_progress_table, scan_projects, sync_start_here_progress
from .templates import (
    AGENTS_MD,
    CLAUDE_MD,
    DECISION_TEMPLATE,
    DEFAULT_FOLDERS,
    GEMINI_MD,
    GITIGNORE,
    PORTABLE_SKILL_MD,
    PROJECT_HUB_TEMPLATE,
    SOURCE_NOTE_TEMPLATE,
    render_access_local,
    render_first_project,
    render_organisation,
    render_start_here,
)
from .vault import (
    build_project_context,
    capture_to_inbox,
    format_context_markdown,
    resolve_vault,
    search_vault,
)


def _write_if_missing(path: Path, content: str) -> bool:
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def cmd_init(args: argparse.Namespace) -> int:
    vault = Path(args.path).expanduser().resolve()
    vault.mkdir(parents=True, exist_ok=True)
    for folder in DEFAULT_FOLDERS:
        (vault / folder).mkdir(parents=True, exist_ok=True)

    today = datetime.now(timezone.utc).strftime("%d %b %Y")
    project = args.project.strip() or "First Project"
    os_label = f"{platform.system()} {platform.release()} ({platform.machine()})"

    files = {
        vault / ".gitignore": GITIGNORE,
        vault / "AGENTS.md": AGENTS_MD,
        vault / "CLAUDE.md": CLAUDE_MD,
        vault / "GEMINI.md": GEMINI_MD,
        vault / "Organisation.md": render_organisation(project),
        vault / "Start Here.md": render_start_here(project, today),
        vault / "Access-local.md": render_access_local(str(vault), os_label),
        vault / "Templates" / "Project hub.md": PROJECT_HUB_TEMPLATE,
        vault / "Templates" / "Decision.md": DECISION_TEMPLATE,
        vault / "Templates" / "Source note.md": SOURCE_NOTE_TEMPLATE,
        vault / "second-brain" / "SKILL.md": PORTABLE_SKILL_MD,
        vault / "10 Projects" / f"{project}.md": render_first_project(project, args.objective or ""),
    }

    created = [p.relative_to(vault).as_posix() for p, body in files.items() if _write_if_missing(p, body)]
    print(f"Initialized NoteHelm vault at {vault}")
    print(f"Created {len(created)} file(s); existing files were preserved.")
    return 0


def cmd_capture(args: argparse.Namespace) -> int:
    vault = resolve_vault(args.vault)
    note_path = capture_to_inbox(
        vault,
        args.text,
        title=args.title,
        source=args.source,
        source_date=args.date,
    )
    print(f"Saved: {note_path.relative_to(vault).as_posix()}")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    vault = resolve_vault(args.vault)
    hits = search_vault(vault, args.query, limit=args.limit)
    if args.json:
        print(json.dumps([h.__dict__ for h in hits], indent=2))
        return 0
    if not hits:
        print(f"No matches in {vault} for: {args.query}")
        return 1
    for h in hits:
        date_part = f" ({h.source_date})" if h.source_date else ""
        print(f"{h.rel_path}:{h.line_no}{date_part}\n  {h.snippet}")
    return 0


def cmd_context(args: argparse.Namespace) -> int:
    vault = resolve_vault(args.vault)
    ctx = build_project_context(vault, args.project)
    if ctx is None:
        print(f"Project hub not found in {vault / '10 Projects'} matching: {args.project}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(ctx, indent=2))
    else:
        print(format_context_markdown(ctx), end="")
    return 0


def cmd_doctor(args: argparse.Namespace) -> int:
    vault = resolve_vault(args.vault)
    report = run_doctor(vault, check_remote=args.check_remote)
    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(format_doctor_report(report))
    return 0 if report.ok else 1


def cmd_progress(args: argparse.Namespace) -> int:
    vault = resolve_vault(args.vault)
    projects = scan_projects(vault)
    if args.write:
        changed = sync_start_here_progress(vault)
        print("Updated Start Here.md progress board." if changed else "Start Here.md already up to date.")
    if args.json:
        print(json.dumps([p.to_dict() for p in projects], indent=2))
    else:
        print(format_progress_table(projects, markdown=args.markdown))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="notehelm",
        description="CLI toolkit for a local Obsidian + Git second brain across AI agents.",
    )
    parser.add_argument("--version", action="version", version=f"notehelm {__version__}")
    parser.add_argument("--vault", help="Path to local vault (defaults to $NOTEHELM_VAULT, CWD, or ~/SecondBrain)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Create a new NoteHelm second brain vault")
    p_init.add_argument("path", nargs="?", default="~/SecondBrain", help="Target directory for the vault")
    p_init.add_argument("--project", default="First Project", help="Name of the starter project hub")
    p_init.add_argument("--objective", default="", help="Optional objective for the starter project")
    p_init.set_defaults(func=cmd_init)

    p_cap = sub.add_parser("capture", help="Save a timestamped note into 00 Inbox without overwriting")
    p_cap.add_argument("text", help="Note content to capture")
    p_cap.add_argument("--title", help="Optional note title")
    p_cap.add_argument("--source", help="Origin (URL, chat, PR, book)")
    p_cap.add_argument("--date", help="Original source date if known")
    p_cap.set_defaults(func=cmd_capture)

    p_search = sub.add_parser("search", help="Search notes with cited paths and dates")
    p_search.add_argument("query", help="Search terms")
    p_search.add_argument("--limit", type=int, default=20, help="Max results")
    p_search.add_argument("--json", action="store_true", help="Output JSON")
    p_search.set_defaults(func=cmd_search)

    p_ctx = sub.add_parser("context", help="Print a project hub and linked notes for an AI session")
    p_ctx.add_argument("project", help="Project name or partial match in 10 Projects/")
    p_ctx.add_argument("--json", action="store_true", help="Output JSON")
    p_ctx.set_defaults(func=cmd_context)

    p_doc = sub.add_parser("doctor", help="Check broken wiki-links, leaked secrets, .gitignore, and GitHub privacy")
    p_doc.add_argument("--check-remote", action="store_true", help="Verify GitHub remote visibility via gh CLI")
    p_doc.add_argument("--json", action="store_true", help="Output JSON")
    p_doc.set_defaults(func=cmd_doctor)

    p_prog = sub.add_parser("progress", help="Show or sync project Plan & Progress across 10 Projects/")
    p_prog.add_argument("--markdown", action="store_true", help="Format output as Markdown table")
    p_prog.add_argument("--write", action="store_true", help="Update the progress table inside Start Here.md")
    p_prog.add_argument("--json", action="store_true", help="Output JSON")
    p_prog.set_defaults(func=cmd_progress)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))
