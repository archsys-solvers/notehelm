"""One-screen vault dashboard: health, git sync, inbox, agent files, and project progress."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path

from .agents import sync_agent_files
from .backup import _parse_porcelain_z
from .doctor import _git, run_doctor
from .progress import scan_projects

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
CYAN = "\033[36m"


@dataclass
class VaultStatus:
    vault: str
    healthy: bool
    note_count: int
    broken_links: int
    secret_findings: int
    missing_ignores: list[str] = field(default_factory=list)
    tracked_sensitive: list[str] = field(default_factory=list)
    remote_repo: str | None = None
    remote_visibility: str | None = None
    is_git: bool = False
    branch: str | None = None
    head: str | None = None
    upstream: str | None = None
    ahead: int = 0
    behind: int = 0
    uncommitted: int = 0
    inbox_count: int = 0
    agents_in_sync: int = 0
    agents_total: int = 0
    agents_out_of_sync: list[str] = field(default_factory=list)
    projects: list[dict[str, object]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def _git_out(vault: Path, *args: str) -> str | None:
    proc = _git(vault, *args)
    if proc is None or proc.returncode != 0:
        return None
    return proc.stdout.strip()


def collect_status(vault: Path, *, check_remote: bool = False) -> VaultStatus:
    """Gather a read-only snapshot of the vault. Never writes files or touches Git state."""
    vault = vault.expanduser().resolve()
    doctor = run_doctor(vault, check_remote=check_remote)
    status = VaultStatus(
        vault=str(vault),
        healthy=doctor.ok,
        note_count=doctor.note_count,
        broken_links=len(doctor.broken_links),
        secret_findings=len(doctor.secret_findings),
        missing_ignores=list(doctor.missing_ignores),
        tracked_sensitive=list(doctor.tracked_sensitive),
        remote_repo=doctor.remote_repo,
        remote_visibility=doctor.remote_visibility,
        warnings=[w for w in doctor.warnings if "not a Git repository" not in w],
    )

    if (vault / ".git").exists():
        status.is_git = True
        status.branch = _git_out(vault, "symbolic-ref", "--quiet", "--short", "HEAD")
        status.head = _git_out(vault, "rev-parse", "--short", "HEAD")
        status.upstream = _git_out(vault, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
        if status.upstream and status.head:
            counts = _git_out(vault, "rev-list", "--left-right", "--count", "HEAD...@{u}")
            if counts:
                bits = counts.split()
                if len(bits) == 2 and bits[0].isdigit() and bits[1].isdigit():
                    status.ahead, status.behind = int(bits[0]), int(bits[1])
        proc = _git(vault, "status", "--porcelain=v1", "-z", "-uall")
        if proc is not None and proc.returncode == 0:
            status.uncommitted = len(_parse_porcelain_z(proc.stdout))

    inbox = vault / "00 Inbox"
    if inbox.is_dir():
        status.inbox_count = sum(1 for p in inbox.glob("*.md") if p.is_file())

    agents = sync_agent_files(vault, check=True)
    status.agents_total = len(agents.items)
    status.agents_in_sync = sum(1 for item in agents.items if item.action == "in_sync")
    status.agents_out_of_sync = [item.target for item in agents.items if item.action != "in_sync"]

    status.projects = [p.to_dict() for p in scan_projects(vault)]
    return status


def _paint(text: str, code: str, color: bool) -> str:
    return f"{code}{text}{RESET}" if color else text


def _dot(code: str, color: bool) -> str:
    return _paint("●", code, color)


def _pct_label(percent: float) -> str:
    return f"{int(percent)}%" if float(percent).is_integer() else f"{percent:.1f}%"


def _shorten(text: str, width: int) -> str:
    return text if len(text) <= width else text[: width - 3].rstrip() + "..."


def format_status(status: VaultStatus, *, color: bool = False) -> str:
    label = lambda name: _paint(f"{name:<9}", BOLD, color)  # noqa: E731
    lines = [
        f"{_paint('NoteHelm', BOLD + CYAN, color)} {_paint('·', DIM, color)} {status.vault}",
        "",
    ]

    # Health
    if status.healthy:
        detail = f"{status.note_count} notes · 0 broken links · secrets clean"
        if status.remote_visibility == "PRIVATE":
            detail += " · remote private"
        lines.append(f"{label('Health')} {_dot(GREEN, color)} healthy {_paint(detail, DIM, color)}")
    else:
        problems = []
        if status.broken_links:
            problems.append(f"{status.broken_links} broken links")
        if status.secret_findings:
            problems.append(f"{status.secret_findings} possible secrets")
        if status.missing_ignores:
            problems.append(f"{len(status.missing_ignores)} missing .gitignore rules")
        if status.tracked_sensitive:
            problems.append(f"{len(status.tracked_sensitive)} sensitive files tracked")
        if status.remote_visibility and status.remote_visibility != "PRIVATE":
            problems.append(f"remote is {status.remote_visibility}")
        lines.append(
            f"{label('Health')} {_dot(RED, color)} issues {_paint(' · '.join(problems), DIM, color)}"
            f" {_paint('(run notehelm doctor)', DIM, color)}"
        )

    # Git
    if not status.is_git:
        lines.append(f"{label('Git')} {_dot(YELLOW, color)} not a git repo yet {_paint('(run git init)', DIM, color)}")
    else:
        where = f"{status.branch or 'detached'} @ {status.head or 'no commits'}"
        notes = []
        code = GREEN
        if status.behind:
            notes.append(f"behind {status.behind}")
            code = RED
        if status.ahead:
            notes.append(f"{status.ahead} to push")
            code = YELLOW if code != RED else code
        if status.uncommitted:
            notes.append(f"{status.uncommitted} uncommitted")
            code = YELLOW if code != RED else code
        if not status.upstream:
            notes.append("no upstream")
            code = YELLOW if code != RED else code
        if not notes:
            notes.append(f"synced with {status.upstream} · clean tree")
        lines.append(f"{label('Git')} {_dot(code, color)} {where} {_paint(' · '.join(notes), DIM, color)}")

    # Inbox
    if status.inbox_count == 0:
        lines.append(f"{label('Inbox')} {_dot(GREEN, color)} empty {_paint('nothing to sort', DIM, color)}")
    else:
        word = "note" if status.inbox_count == 1 else "notes"
        lines.append(
            f"{label('Inbox')} {_dot(YELLOW, color)} {status.inbox_count} {word} to sort"
            f" {_paint('in 00 Inbox', DIM, color)}"
        )

    # Agents
    if status.agents_total and status.agents_in_sync == status.agents_total:
        lines.append(
            f"{label('Agents')} {_dot(GREEN, color)} {status.agents_in_sync}/{status.agents_total} in sync"
            f" {_paint('AGENTS · CLAUDE · GEMINI · Cursor', DIM, color)}"
        )
    else:
        lines.append(
            f"{label('Agents')} {_dot(YELLOW, color)} {status.agents_in_sync}/{status.agents_total} in sync"
            f" {_paint('needs: ' + ', '.join(status.agents_out_of_sync) + ' (run notehelm agents sync)', DIM, color)}"
        )

    # Projects
    lines.append("")
    lines.append(_paint("Projects", BOLD, color))
    if not status.projects:
        lines.append(_paint("  no project hubs in 10 Projects/", DIM, color))
    else:
        name_w = min(28, max(len(str(p["name"])) for p in status.projects))
        for p in status.projects:
            pct = float(p["percent"])  # type: ignore[arg-type]
            bar_code = GREEN if pct >= 75 else (CYAN if pct >= 35 else YELLOW)
            name = _shorten(str(p["name"]), name_w)
            frac = f"{p['done']}/{p['total']}"
            nxt = _shorten(str(p["next_step"]), 60)
            lines.append(
                f"  {name:<{name_w}}  {_paint(str(p['bar']), bar_code, color)}  "
                f"{_pct_label(pct):>6}  {frac:>7}  {_paint(nxt, DIM, color)}"
            )

    for warn in status.warnings:
        lines.append(f"{_paint('WARN', YELLOW, color)} {warn}")
    return "\n".join(lines)
