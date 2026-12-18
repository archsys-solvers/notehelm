"""Multi-agent instruction sync (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, Cursor rules)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

from .templates import AGENTS_MD, CLAUDE_MD, CURSOR_RULE_MDC, GEMINI_MD

AGENT_TARGETS: dict[str, tuple[str, str, str]] = {
    "agents": ("AGENTS.md", AGENTS_MD, "Codex, Cursor, Antigravity"),
    "claude": ("CLAUDE.md", CLAUDE_MD, "Claude Code"),
    "gemini": ("GEMINI.md", GEMINI_MD, "Gemini CLI, Antigravity"),
    "cursor": (".cursor/rules/second-brain.mdc", CURSOR_RULE_MDC, "Cursor"),
}

ALL_AGENT_TARGET_NAMES: tuple[str, ...] = tuple(AGENT_TARGETS.keys())


@dataclass
class AgentFileStatus:
    target: str
    rel_path: str
    tools: str
    action: str
    detail: str = ""

    def to_dict(self) -> dict[str, str]:
        return {
            "target": self.target,
            "path": self.rel_path,
            "tools": self.tools,
            "action": self.action,
            "detail": self.detail,
        }


@dataclass
class AgentsSyncReport:
    vault: str
    mode: str
    items: list[AgentFileStatus] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        if self.errors:
            return False
        if self.mode == "check":
            return all(item.action == "in_sync" for item in self.items)
        return True

    def to_dict(self) -> dict[str, object]:
        return {
            "ok": self.ok,
            "vault": self.vault,
            "mode": self.mode,
            "items": [item.to_dict() for item in self.items],
            "errors": self.errors,
        }


def _norm_text(text: str) -> str:
    return text.replace("\r\n", "\n").rstrip("\n")


def parse_agent_targets(raw: str | Sequence[str] | None) -> list[str]:
    """Parse a comma-separated string or sequence of target names."""
    if raw is None:
        return list(ALL_AGENT_TARGET_NAMES)
    if isinstance(raw, str):
        tokens = [part.strip().lower() for part in raw.split(",") if part.strip()]
    else:
        tokens = []
        for entry in raw:
            tokens.extend(part.strip().lower() for part in entry.split(",") if part.strip())
    if not tokens or "all" in tokens:
        return list(ALL_AGENT_TARGET_NAMES)

    selected: list[str] = []
    unknown: list[str] = []
    for tok in tokens:
        if tok in AGENT_TARGETS:
            if tok not in selected:
                selected.append(tok)
        else:
            unknown.append(tok)
    if unknown:
        valid = ", ".join(ALL_AGENT_TARGET_NAMES)
        raise ValueError(f"Unknown agent target(s): {', '.join(unknown)}. Valid targets: {valid}, all.")
    return selected


def sync_agent_files(
    vault: Path,
    *,
    targets: Sequence[str] | str | None = None,
    force: bool = False,
    check: bool = False,
    dry_run: bool = False,
) -> AgentsSyncReport:
    """Create or verify agent instruction files in a NoteHelm vault."""
    vault = vault.expanduser().resolve()
    mode = "check" if check else ("dry-run" if dry_run else "sync")
    report = AgentsSyncReport(vault=str(vault), mode=mode)

    if not vault.is_dir():
        report.errors.append(f"Vault directory does not exist: {vault}")
        return report

    try:
        selected = parse_agent_targets(targets)
    except ValueError as exc:
        report.errors.append(str(exc))
        return report

    for name in selected:
        rel_path, expected, tools = AGENT_TARGETS[name]
        file_path = vault / rel_path

        if not file_path.exists():
            if check:
                report.items.append(
                    AgentFileStatus(name, rel_path, tools, "missing", "file does not exist")
                )
            elif dry_run:
                report.items.append(
                    AgentFileStatus(name, rel_path, tools, "would_create", "would write template")
                )
            else:
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_text(expected, encoding="utf-8")
                report.items.append(
                    AgentFileStatus(name, rel_path, tools, "created", "written")
                )
            continue

        try:
            existing = file_path.read_text(encoding="utf-8")
        except OSError as exc:
            report.errors.append(f"Could not read {rel_path}: {exc}")
            continue

        if _norm_text(existing) == _norm_text(expected):
            report.items.append(
                AgentFileStatus(name, rel_path, tools, "in_sync", "matches template")
            )
        elif check:
            report.items.append(
                AgentFileStatus(name, rel_path, tools, "drifted", "differs from template")
            )
        elif force:
            if dry_run:
                report.items.append(
                    AgentFileStatus(name, rel_path, tools, "would_update", "would overwrite with template")
                )
            else:
                file_path.write_text(expected, encoding="utf-8")
                report.items.append(
                    AgentFileStatus(name, rel_path, tools, "updated", "overwritten with template")
                )
        else:
            report.items.append(
                AgentFileStatus(
                    name,
                    rel_path,
                    tools,
                    "skipped",
                    "exists with custom content (pass --force to overwrite)",
                )
            )

    return report


def format_agents_report(report: AgentsSyncReport) -> str:
    label_map = {
        "in_sync": "OK  ",
        "created": "NEW ",
        "updated": "UPD ",
        "skipped": "SKIP",
        "would_create": "DRY ",
        "would_update": "DRY ",
        "missing": "FAIL",
        "drifted": "FAIL",
    }
    lines = [f"NoteHelm Agents Sync ({report.mode}): {report.vault}"]
    for item in report.items:
        tag = label_map.get(item.action, "INFO")
        detail = f" ({item.detail})" if item.detail else ""
        lines.append(f"{tag} {item.rel_path} [{item.tools}]{detail}")
    for err in report.errors:
        lines.append(f"FAIL {err}")
    if report.mode == "check":
        lines.append("RESULT: IN SYNC" if report.ok else "RESULT: OUT OF SYNC")
    elif report.errors:
        lines.append("RESULT: FAILED")
    else:
        lines.append("RESULT: OK")
    return "\n".join(lines)
