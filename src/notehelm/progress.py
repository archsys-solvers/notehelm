"""Project Plan & Progress parser and Start Here dashboard sync."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

STATUS_RE = re.compile(r"^\*\*Status:\*\*\s*(.+)$", re.MULTILINE)
NEXT_RE = re.compile(r"^\*\*Next step:\*\*\s*(.+)$", re.MULTILINE)
EXPLICIT_PROGRESS_RE = re.compile(r"^\*\*Progress:\*\*\s*`?(\d+)\s*/\s*(\d+)`?", re.MULTILINE)
CHECKBOX_DONE_RE = re.compile(r"^\s*-\s+\[[xX]\]\s+(.+)$")
CHECKBOX_TODO_RE = re.compile(r"^\s*-\s+\[ \]\s+(.+)$")


@dataclass
class ProjectProgress:
    name: str
    rel_path: str
    status: str
    done: int
    total: int
    next_step: str

    @property
    def percent(self) -> float:
        return (self.done / self.total * 100.0) if self.total > 0 else 0.0

    @property
    def bar(self) -> str:
        filled = round(self.percent / 10.0) if self.total > 0 else 0
        filled = max(0, min(10, filled))
        return "█" * filled + "░" * (10 - filled)

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "path": self.rel_path,
            "status": self.status,
            "done": self.done,
            "total": self.total,
            "percent": round(self.percent, 1),
            "bar": self.bar,
            "next_step": self.next_step,
        }


def _short_status(raw: str) -> str:
    head = raw.strip().split("(")[0].strip()
    return head[:1].upper() + head[1:] if head else "Unknown"


def scan_projects(vault: Path) -> list[ProjectProgress]:
    """Read every project hub in `10 Projects/*.md` and compute progress."""
    projects_dir = vault / "10 Projects"
    if not projects_dir.is_dir():
        return []

    rows: list[ProjectProgress] = []
    for path in sorted(projects_dir.glob("*.md"), key=lambda p: p.name.lower()):
        text = path.read_text(encoding="utf-8")
        status_m = STATUS_RE.search(text)
        status = _short_status(status_m.group(1)) if status_m else "Unknown"

        done_boxes = 0
        todo_boxes: list[str] = []
        for line in text.splitlines():
            if CHECKBOX_DONE_RE.match(line):
                done_boxes += 1
            else:
                todo_m = CHECKBOX_TODO_RE.match(line)
                if todo_m:
                    todo_boxes.append(todo_m.group(1).strip())

        total_boxes = done_boxes + len(todo_boxes)
        explicit = EXPLICIT_PROGRESS_RE.search(text)
        if explicit:
            exp_done, exp_total = int(explicit.group(1)), int(explicit.group(2))
            # Respect explicit totals (e.g. 20 / 150 lab steps) only when strictly larger than hub checkboxes.
            if exp_total > total_boxes:
                done, total = exp_done, exp_total
            else:
                done, total = done_boxes, total_boxes
        else:
            done, total = done_boxes, total_boxes

        next_m = NEXT_RE.search(text)
        if next_m:
            next_step = next_m.group(1).strip()
        elif todo_boxes:
            next_step = todo_boxes[0]
        else:
            next_step = "None"

        rows.append(
            ProjectProgress(
                name=path.stem,
                rel_path=path.relative_to(vault).as_posix(),
                status=status,
                done=done,
                total=total,
                next_step=next_step,
            )
        )
    return rows


def format_progress_table(projects: list[ProjectProgress], *, markdown: bool = False) -> str:
    if not projects:
        return "No project hubs found in `10 Projects/`."
    if markdown:
        today = datetime.now(timezone.utc).strftime("%d %b %Y")
        lines = [
            f"## Projects Plan & Progress (as of {today})",
            "",
            "| Project | Status | Progress | Bar | Next step |",
            "|---|---|---|---|---|",
        ]
        for p in projects:
            pct = f"{p.percent:.1f}%" if p.percent % 1 else f"{int(p.percent)}%"
            safe_next = p.next_step.replace("|", "/")
            lines.append(f"| [[{p.name}]] | {p.status} | `{p.done} / {p.total}` ({pct}) | `{p.bar}` | {safe_next} |")
        return "\n".join(lines)

    name_w = max(len("Project"), *(len(p.name) for p in projects))
    stat_w = max(len("Status"), *(len(p.status) for p in projects))
    lines = [f"{'Project':<{name_w}}  {'Status':<{stat_w}}  {'Progress':<16}  {'Bar':<10}  Next step"]
    lines.append("-" * (name_w + stat_w + 54))
    for p in projects:
        pct = f"{p.percent:.1f}%" if p.percent % 1 else f"{int(p.percent)}%"
        prog = f"{p.done}/{p.total} ({pct})"
        lines.append(f"{p.name:<{name_w}}  {p.status:<{stat_w}}  {prog:<16}  {p.bar}  {p.next_step}")
    return "\n".join(lines)


def sync_start_here_progress(vault: Path) -> bool:
    """Update the `## Projects Plan & Progress` table in `Start Here.md` if present."""
    start_here = vault / "Start Here.md"
    if not start_here.is_file():
        return False
    projects = scan_projects(vault)
    table_block = format_progress_table(projects, markdown=True)
    text = start_here.read_text(encoding="utf-8")
    pattern = re.compile(
        r"## Projects Plan & Progress[^\n]*\n+(?:\|[^\n]*\n)+",
        re.MULTILINE,
    )
    if not pattern.search(text):
        return False
    updated = pattern.sub(table_block + "\n", text, count=1)
    if updated == text:
        return False
    start_here.write_text(updated, encoding="utf-8")
    return True
