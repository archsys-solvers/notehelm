"""Command-line interface for NoteHelm (core v0.1 commands)."""

from __future__ import annotations

import argparse
import io
import json
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from . import __version__
from .agents import format_agents_report, sync_agent_files
from .backup import (
    BackupResult,
    default_commit_message,
    execute_backup,
    format_backup_plan,
    format_backup_result,
    prepare_backup,
    validate_push_preconditions,
)
from .doctor import format_doctor_report, run_doctor
from .progress import format_progress_table, scan_projects, sync_start_here_progress
from .mcp import CLIENT_CONFIGS, McpServer, render_client_config
from .skill import format_skill_report, install_local_skill
from .status import collect_status, format_status
from .web import serve_vault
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
        if not args.json:
            print("Updated Start Here.md progress board." if changed else "Start Here.md already up to date.")
    if args.json:
        print(json.dumps([p.to_dict() for p in projects], indent=2))
    else:
        print(format_progress_table(projects, markdown=args.markdown))
    return 0


def cmd_backup(args: argparse.Namespace) -> int:
    if args.message and not args.commit:
        print("--message requires --commit.", file=sys.stderr)
        return 2
    if args.paths and args.push and not args.commit:
        print("Passing file paths with --push requires --commit (or omit --push to preview).", file=sys.stderr)
        return 2

    vault = resolve_vault(args.vault)
    plan = prepare_backup(
        vault,
        paths=args.paths or None,
        remote_name=args.remote,
        check_remote=not args.skip_remote_check,
    )

    # Default mode: safe read-only preview
    if not args.commit and not args.push:
        if args.json:
            print(json.dumps(plan.to_dict(), indent=2))
        else:
            print(format_backup_plan(plan, full_diff=args.diff))
            if plan.ok:
                if plan.selected_changes:
                    print('\nPreview only. Run with --commit -m "message" to commit, or add --push to commit and push.')
                elif plan.ahead_count > 0 and plan.remote_url:
                    print("\nPreview only. Run with --push to push unpushed commits.")
                else:
                    print("\nPreview only. Working tree is clean.")
        return 0 if plan.ok else 1

    if not plan.ok:
        blocked = BackupResult(plan=plan, error="Backup blocked by pre-flight checks.")
        if args.json:
            print(json.dumps(blocked.to_dict(), indent=2))
        else:
            print(format_backup_plan(plan, full_diff=args.diff))
            print("\nBackup blocked. Fix the issues above and try again.")
        return 1

    if args.push:
        push_err = validate_push_preconditions(plan, skip_remote_check=args.skip_remote_check)
        if push_err:
            blocked = BackupResult(plan=plan, error=push_err)
            if args.json:
                print(json.dumps(blocked.to_dict(), indent=2))
            else:
                print(format_backup_plan(plan, full_diff=args.diff))
                print("")
                print(format_backup_result(blocked))
            return 1

    will_commit = args.commit and bool(plan.selected_changes)
    will_push = args.push
    printed_preview = False

    if will_commit or will_push:
        if not args.json:
            print(format_backup_plan(plan, full_diff=args.diff))
            printed_preview = True

        if not args.yes:
            if args.json or not sys.stdin.isatty():
                err_msg = "Refusing to commit or push non-interactively without --yes."
                if args.json:
                    print(json.dumps(BackupResult(plan=plan, error=err_msg).to_dict(), indent=2))
                else:
                    print(f"\nFAIL {err_msg}", file=sys.stderr)
                return 1

            commit_msg = (args.message or "").strip() or default_commit_message(len(plan.selected_changes))
            if will_commit and will_push:
                prompt = (
                    f'\nCommit {len(plan.selected_changes)} file(s) with "{commit_msg}" '
                    f"and push to {plan.remote_name}/{plan.branch}? [y/N]: "
                )
            elif will_commit:
                prompt = f'\nCommit {len(plan.selected_changes)} file(s) with "{commit_msg}"? [y/N]: '
            else:
                prompt = f"\nPush branch {plan.branch} to {plan.remote_name}? [y/N]: "

            try:
                answer = input(prompt).strip().lower()
            except (EOFError, KeyboardInterrupt):
                print("\nCancelled. No changes were committed or pushed.")
                return 1
            if answer not in ("y", "yes"):
                print("Cancelled. No changes were committed or pushed.")
                return 1

    result = execute_backup(
        plan,
        commit=args.commit,
        push=args.push,
        message=args.message,
        skip_remote_check=args.skip_remote_check,
    )
    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
    else:
        if printed_preview:
            print("")
        print(format_backup_result(result))
    return 0 if result.ok else 1


def cmd_agents_sync(args: argparse.Namespace) -> int:
    if args.check and args.force:
        print("--check is read-only and cannot be combined with --force.", file=sys.stderr)
        return 2
    vault = resolve_vault(args.vault)
    report = sync_agent_files(
        vault,
        targets=args.targets,
        force=args.force,
        check=args.check,
        dry_run=args.dry_run,
    )
    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(format_agents_report(report))
    return 0 if report.ok else 1


def cmd_status(args: argparse.Namespace) -> int:
    vault = resolve_vault(args.vault)
    status = collect_status(vault, check_remote=args.check_remote)
    if args.json:
        print(json.dumps(status.to_dict(), indent=2))
    else:
        use_color = sys.stdout.isatty() and not args.no_color and not os.environ.get("NO_COLOR")
        print(format_status(status, color=use_color))
    return 0 if status.healthy else 1


def cmd_serve(args: argparse.Namespace) -> int:
    vault = Path.cwd() if args.demo else resolve_vault(args.vault)
    return serve_vault(
        vault,
        host=args.host,
        port=args.port,
        open_browser=args.open,
        check_remote=args.check_remote,
        export_dir=Path(args.export) if args.export else None,
        demo=args.demo,
    )


def cmd_mcp(args: argparse.Namespace) -> int:
    vault = resolve_vault(args.vault)
    if args.print_config:
        clients = list(CLIENT_CONFIGS) if args.print_config == "all" else [args.print_config]
        if len(clients) == 1:
            label, where = CLIENT_CONFIGS[clients[0]]
            print(f"# {label}: {where}", file=sys.stderr)
            print(render_client_config(clients[0], vault, read_only=args.read_only))
            return 0
        blocks = []
        for client in clients:
            label, where = CLIENT_CONFIGS[client]
            blocks.append(f"# {label}: {where}\n{render_client_config(client, vault, read_only=args.read_only)}")
        print("\n\n".join(blocks))
        return 0
    server = McpServer(vault, read_only=args.read_only)
    # MCP stdio is UTF-8 with bare \n line endings on every OS.
    instream = (
        io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", errors="replace")
        if hasattr(sys.stdin, "buffer")
        else sys.stdin
    )
    outstream = (
        io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", newline="\n", write_through=True)
        if hasattr(sys.stdout, "buffer")
        else sys.stdout
    )
    try:
        return server.serve(instream, outstream)
    except KeyboardInterrupt:
        return 0


def cmd_skill_install(args: argparse.Namespace) -> int:
    if args.check and args.force:
        print("--check is read-only and cannot be combined with --force.", file=sys.stderr)
        return 2
    vault = resolve_vault(args.vault)
    home = Path(args.home) if args.home else None
    report = install_local_skill(
        vault,
        targets=args.targets,
        skill_name=args.name,
        remote_repo=args.remote_repo,
        home_dir=home,
        copy=args.copy,
        force=args.force,
        check=args.check,
        dry_run=args.dry_run,
    )
    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(format_skill_report(report))
    return 0 if report.ok else 1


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

    p_status = sub.add_parser("status", help="One-screen dashboard: health, git sync, inbox, agents, projects")
    p_status.add_argument("--check-remote", action="store_true", help="Also verify GitHub remote visibility via gh CLI")
    p_status.add_argument("--no-color", action="store_true", help="Disable colored output")
    p_status.add_argument("--json", action="store_true", help="Output JSON")
    p_status.set_defaults(func=cmd_status)

    p_serve = sub.add_parser("serve", help="Run local read-only web dashboard or export a static site")
    p_serve.add_argument("--host", default="127.0.0.1", help="Host address to bind (default: 127.0.0.1)")
    p_serve.add_argument("--port", type=int, default=8787, help="Port to listen on (default: 8787)")
    p_serve.add_argument("--open", action="store_true", help="Open the dashboard in your default browser")
    p_serve.add_argument("--check-remote", action="store_true", help="Also verify GitHub remote visibility via gh CLI")
    p_serve.add_argument("--export", metavar="DIR", help="Export a self-contained static HTML site into DIR")
    p_serve.add_argument("--demo", action="store_true", help="Use a built-in sample vault (safe for public demos)")
    p_serve.set_defaults(func=cmd_serve)

    p_mcp = sub.add_parser("mcp", help="Run a local MCP server on stdio so AI agents can use the vault safely")
    p_mcp.add_argument("--read-only", action="store_true", help="Hide tools that write notes (capture, progress)")
    p_mcp.add_argument(
        "--print-config",
        choices=[*CLIENT_CONFIGS, "all"],
        metavar="CLIENT",
        help="Print a setup snippet instead of serving: " + ", ".join([*CLIENT_CONFIGS, "all"]),
    )
    p_mcp.set_defaults(func=cmd_mcp)

    p_bak = sub.add_parser("backup", help="Run doctor, preview git status/diff, and safely commit or push")
    p_bak.add_argument("paths", nargs="*", help="Optional files or folders to include in this backup")
    p_bak.add_argument("--commit", action="store_true", help="Commit the approved files")
    p_bak.add_argument("--push", action="store_true", help="Push branch to remote (never force-pushes) and verify SHA")
    p_bak.add_argument("-m", "--message", help="Commit message (used with --commit)")
    p_bak.add_argument("--remote", default="origin", help="Git remote name (default: origin)")
    p_bak.add_argument("-y", "--yes", action="store_true", help="Skip interactive confirmation prompt")
    p_bak.add_argument("--diff", action="store_true", help="Show full diff output without truncation")
    p_bak.add_argument("--skip-remote-check", action="store_true", help="Skip GitHub visibility check via gh CLI")
    p_bak.add_argument("--json", action="store_true", help="Output JSON")
    p_bak.set_defaults(func=cmd_backup)

    p_agents = sub.add_parser("agents", help="Manage vault agent instruction files")
    agents_sub = p_agents.add_subparsers(dest="agents_command", required=True)
    p_agents_sync = agents_sub.add_parser(
        "sync",
        help="Generate and sync AGENTS.md, CLAUDE.md, GEMINI.md, and Cursor rules",
    )
    p_agents_sync.add_argument(
        "--targets",
        default="all",
        help="Comma-separated targets: agents, claude, gemini, cursor, or all (default: all)",
    )
    p_agents_sync.add_argument("--check", action="store_true", help="Check whether files exist and match templates")
    p_agents_sync.add_argument("--dry-run", action="store_true", help="Preview changes without writing files")
    p_agents_sync.add_argument("--force", action="store_true", help="Overwrite customized agent files with templates")
    p_agents_sync.add_argument("--json", action="store_true", help="Output JSON")
    p_agents_sync.set_defaults(func=cmd_agents_sync)

    p_skill = sub.add_parser("skill", help="Manage machine-local agent skills for this vault")
    skill_sub = p_skill.add_subparsers(dest="skill_command", required=True)
    p_skill_install = skill_sub.add_parser(
        "install",
        help="Install machine-local second-brain skill into ~/.agents, ~/.claude, and ~/.codex",
    )
    p_skill_install.add_argument(
        "--targets",
        default="all",
        help="Comma-separated targets: agents, claude, codex, or all (default: all)",
    )
    p_skill_install.add_argument("--name", default="second-brain", help="Skill folder name (default: second-brain)")
    p_skill_install.add_argument("--remote-repo", help="Optional private backup repo slug (auto-detected from origin)")
    p_skill_install.add_argument("--home", help="Override home directory for skill installation")
    p_skill_install.add_argument("--copy", action="store_true", help="Copy SKILL.md to each target instead of symlinking")
    p_skill_install.add_argument("--check", action="store_true", help="Check whether installed skills match this vault")
    p_skill_install.add_argument("--dry-run", action="store_true", help="Preview installation without writing files")
    p_skill_install.add_argument("--force", action="store_true", help="Overwrite existing customized skills or links")
    p_skill_install.add_argument("--json", action="store_true", help="Output JSON")
    p_skill_install.set_defaults(func=cmd_skill_install)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))
