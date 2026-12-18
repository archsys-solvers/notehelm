"""Machine-local second-brain skill installer (`~/.agents`, `~/.claude`, `~/.codex`)."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

from .doctor import _git, parse_github_slug
from .templates import render_local_skill

SKILL_TARGETS: dict[str, tuple[str, str]] = {
    "agents": (".agents/skills", "Antigravity / shared ~/.agents"),
    "claude": (".claude/skills", "Claude Code"),
    "codex": (".codex/skills", "Codex"),
}

ALL_SKILL_TARGET_NAMES: tuple[str, ...] = tuple(SKILL_TARGETS.keys())
SKILL_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


@dataclass
class SkillInstallItem:
    target: str
    path: str
    tools: str
    action: str
    method: str = "file"
    detail: str = ""

    def to_dict(self) -> dict[str, str]:
        return {
            "target": self.target,
            "path": self.path,
            "tools": self.tools,
            "action": self.action,
            "method": self.method,
            "detail": self.detail,
        }


@dataclass
class SkillInstallReport:
    vault: str
    home: str
    skill_name: str
    remote_repo: str
    mode: str
    items: list[SkillInstallItem] = field(default_factory=list)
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
            "home": self.home,
            "skill_name": self.skill_name,
            "remote_repo": self.remote_repo,
            "mode": self.mode,
            "items": [item.to_dict() for item in self.items],
            "errors": self.errors,
        }


def _norm_text(text: str) -> str:
    return text.replace("\r\n", "\n").rstrip("\n")


def _is_within(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def parse_skill_targets(raw: str | Sequence[str] | None) -> list[str]:
    if raw is None:
        return list(ALL_SKILL_TARGET_NAMES)
    if isinstance(raw, str):
        tokens = [part.strip().lower() for part in raw.split(",") if part.strip()]
    else:
        tokens = []
        for entry in raw:
            tokens.extend(part.strip().lower() for part in entry.split(",") if part.strip())
    if not tokens or "all" in tokens:
        return list(ALL_SKILL_TARGET_NAMES)

    selected: list[str] = []
    unknown: list[str] = []
    for tok in tokens:
        if tok in SKILL_TARGETS:
            if tok not in selected:
                selected.append(tok)
        else:
            unknown.append(tok)
    if unknown:
        valid = ", ".join(ALL_SKILL_TARGET_NAMES)
        raise ValueError(f"Unknown skill target(s): {', '.join(unknown)}. Valid targets: {valid}, all.")
    return selected


def _detect_remote_slug(vault: Path) -> str:
    if not (vault / ".git").exists():
        return ""
    rem = _git(vault, "remote", "get-url", "origin")
    if rem and rem.returncode == 0 and rem.stdout.strip():
        return parse_github_slug(rem.stdout) or ""
    return ""


def _sync_file_target(
    target_name: str,
    target_dir: Path,
    tools: str,
    expected: str,
    *,
    force: bool,
    check: bool,
    dry_run: bool,
    report: SkillInstallReport,
) -> None:
    skill_file = target_dir / "SKILL.md"

    if target_dir.is_symlink():
        if check:
            if skill_file.is_file():
                try:
                    existing = skill_file.read_text(encoding="utf-8")
                    if _norm_text(existing) == _norm_text(expected):
                        report.items.append(
                            SkillInstallItem(target_name, str(target_dir), tools, "in_sync", "symlink", "matches skill")
                        )
                        return
                except OSError:
                    pass
            report.items.append(
                SkillInstallItem(target_name, str(target_dir), tools, "drifted", "symlink", "symlink target differs")
            )
            return
        if not force:
            report.items.append(
                SkillInstallItem(
                    target_name,
                    str(target_dir),
                    tools,
                    "skipped",
                    "symlink",
                    "exists as symlink (pass --force to replace)",
                )
            )
            return
        if dry_run:
            report.items.append(
                SkillInstallItem(
                    target_name,
                    str(skill_file),
                    tools,
                    "would_update",
                    "file",
                    "would replace symlink with SKILL.md",
                )
            )
            return
        target_dir.unlink()

    elif target_dir.exists() and not target_dir.is_dir():
        report.errors.append(f"Target path exists as a regular file: {target_dir}")
        return

    if not skill_file.exists():
        if check:
            report.items.append(
                SkillInstallItem(target_name, str(skill_file), tools, "missing", "file", "SKILL.md not installed")
            )
        elif dry_run:
            report.items.append(
                SkillInstallItem(target_name, str(skill_file), tools, "would_create", "file", "would write SKILL.md")
            )
        else:
            target_dir.mkdir(parents=True, exist_ok=True)
            skill_file.write_text(expected, encoding="utf-8")
            report.items.append(
                SkillInstallItem(target_name, str(skill_file), tools, "created", "file", "written")
            )
        return

    try:
        existing = skill_file.read_text(encoding="utf-8")
    except OSError as exc:
        report.errors.append(f"Could not read {skill_file}: {exc}")
        return

    if _norm_text(existing) == _norm_text(expected):
        report.items.append(
            SkillInstallItem(target_name, str(skill_file), tools, "in_sync", "file", "matches rendered skill")
        )
    elif check:
        report.items.append(
            SkillInstallItem(target_name, str(skill_file), tools, "drifted", "file", "differs from vault path/template")
        )
    elif force:
        if dry_run:
            report.items.append(
                SkillInstallItem(target_name, str(skill_file), tools, "would_update", "file", "would overwrite SKILL.md")
            )
        else:
            skill_file.write_text(expected, encoding="utf-8")
            report.items.append(
                SkillInstallItem(target_name, str(skill_file), tools, "updated", "file", "overwritten")
            )
    else:
        report.items.append(
            SkillInstallItem(
                target_name,
                str(skill_file),
                tools,
                "skipped",
                "file",
                "exists with custom content (pass --force to overwrite)",
            )
        )


def _sync_linked_target(
    target_name: str,
    target_dir: Path,
    canonical_dir: Path,
    tools: str,
    expected: str,
    *,
    force: bool,
    check: bool,
    dry_run: bool,
    report: SkillInstallReport,
) -> None:
    if target_dir.is_symlink():
        points_to_canonical = False
        try:
            points_to_canonical = target_dir.resolve() == canonical_dir.resolve()
        except OSError:
            points_to_canonical = False

        if points_to_canonical and (canonical_dir / "SKILL.md").is_file():
            report.items.append(
                SkillInstallItem(
                    target_name,
                    str(target_dir),
                    tools,
                    "in_sync",
                    "symlink",
                    f"symlinked to {canonical_dir}",
                )
            )
            return

        if check:
            report.items.append(
                SkillInstallItem(
                    target_name,
                    str(target_dir),
                    tools,
                    "drifted",
                    "symlink",
                    f"symlink does not point to {canonical_dir}",
                )
            )
            return

        if not force:
            report.items.append(
                SkillInstallItem(
                    target_name,
                    str(target_dir),
                    tools,
                    "skipped",
                    "symlink",
                    "symlink points elsewhere (pass --force to replace)",
                )
            )
            return

        if dry_run:
            report.items.append(
                SkillInstallItem(
                    target_name,
                    str(target_dir),
                    tools,
                    "would_update",
                    "symlink",
                    f"would relink to {canonical_dir}",
                )
            )
            return

        target_dir.unlink()
        try:
            os.symlink(canonical_dir, target_dir, target_is_directory=True)
            report.items.append(
                SkillInstallItem(
                    target_name,
                    str(target_dir),
                    tools,
                    "updated",
                    "symlink",
                    f"symlinked to {canonical_dir}",
                )
            )
        except OSError:
            target_dir.mkdir(parents=True, exist_ok=True)
            (target_dir / "SKILL.md").write_text(expected, encoding="utf-8")
            report.items.append(
                SkillInstallItem(
                    target_name,
                    str(target_dir / "SKILL.md"),
                    tools,
                    "updated",
                    "copy",
                    "symlink unavailable; wrote copy",
                )
            )
        return

    if target_dir.exists():
        # Existing real directory or file: never rmtree, safely handle SKILL.md inside.
        _sync_file_target(
            target_name,
            target_dir,
            tools,
            expected,
            force=force,
            check=check,
            dry_run=dry_run,
            report=report,
        )
        return

    # Target does not exist yet
    if check:
        report.items.append(
            SkillInstallItem(target_name, str(target_dir), tools, "missing", "symlink", "skill link not installed")
        )
        return

    if dry_run:
        report.items.append(
            SkillInstallItem(
                target_name,
                str(target_dir),
                tools,
                "would_create",
                "symlink",
                f"would symlink to {canonical_dir}",
            )
        )
        return

    target_dir.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.symlink(canonical_dir, target_dir, target_is_directory=True)
        report.items.append(
            SkillInstallItem(
                target_name,
                str(target_dir),
                tools,
                "symlinked",
                "symlink",
                f"-> {canonical_dir}",
            )
        )
    except OSError:
        target_dir.mkdir(parents=True, exist_ok=True)
        skill_file = target_dir / "SKILL.md"
        skill_file.write_text(expected, encoding="utf-8")
        report.items.append(
            SkillInstallItem(
                target_name,
                str(skill_file),
                tools,
                "copied",
                "copy",
                "symlink unavailable; copied SKILL.md",
            )
        )


def install_local_skill(
    vault: Path,
    *,
    targets: Sequence[str] | str | None = None,
    skill_name: str = "second-brain",
    remote_repo: str | None = None,
    home_dir: Path | None = None,
    copy: bool = False,
    force: bool = False,
    check: bool = False,
    dry_run: bool = False,
) -> SkillInstallReport:
    """Install a machine-local skill pointing to `vault` across local agent skill directories."""
    vault = vault.expanduser().resolve()
    home = (home_dir or Path.home()).expanduser().resolve()
    mode = "check" if check else ("dry-run" if dry_run else "install")
    clean_name = skill_name.strip()
    detected_repo = remote_repo.strip() if remote_repo is not None else _detect_remote_slug(vault)

    report = SkillInstallReport(
        vault=str(vault),
        home=str(home),
        skill_name=clean_name,
        remote_repo=detected_repo,
        mode=mode,
    )

    if not vault.is_dir():
        report.errors.append(f"Vault directory does not exist: {vault}")
        return report

    if not SKILL_NAME_RE.match(clean_name):
        report.errors.append(f"Invalid skill name '{skill_name}'. Use letters, digits, '.', '_' or '-'.")
        return report

    try:
        selected = parse_skill_targets(targets)
    except ValueError as exc:
        report.errors.append(str(exc))
        return report

    # Guard against accidentally writing machine-local paths inside the Git-tracked vault.
    for name in selected:
        rel_root, _ = SKILL_TARGETS[name]
        candidate_dir = home / rel_root / clean_name
        if _is_within(candidate_dir, vault):
            report.errors.append(
                "Refusing to install machine-local skill inside the vault directory "
                "(local paths must stay outside Git)."
            )
            return report

    expected = render_local_skill(str(vault), detected_repo)
    primary = "agents" if "agents" in selected else selected[0]
    primary_rel, primary_tools = SKILL_TARGETS[primary]
    canonical_dir = home / primary_rel / clean_name

    # Process primary first so secondary symlinks point to an existing canonical directory.
    ordered = [primary] + [name for name in selected if name != primary]

    for name in ordered:
        rel_root, tools = SKILL_TARGETS[name]
        target_dir = home / rel_root / clean_name
        if name == primary or copy:
            _sync_file_target(
                name,
                target_dir,
                tools,
                expected,
                force=force,
                check=check,
                dry_run=dry_run,
                report=report,
            )
        else:
            _sync_linked_target(
                name,
                target_dir,
                canonical_dir,
                tools,
                expected,
                force=force,
                check=check,
                dry_run=dry_run,
                report=report,
            )

    return report


def format_skill_report(report: SkillInstallReport) -> str:
    label_map = {
        "in_sync": "OK  ",
        "created": "NEW ",
        "symlinked": "LINK",
        "copied": "COPY",
        "updated": "UPD ",
        "skipped": "SKIP",
        "would_create": "DRY ",
        "would_update": "DRY ",
        "missing": "FAIL",
        "drifted": "FAIL",
    }
    lines = [
        f"NoteHelm Skill Install ({report.mode}): {report.skill_name}",
        f"Vault: {report.vault}",
    ]
    if report.remote_repo:
        lines.append(f"Backup repo: {report.remote_repo}")
    for item in report.items:
        tag = label_map.get(item.action, "INFO")
        detail = f" ({item.detail})" if item.detail else ""
        lines.append(f"{tag} {item.path} [{item.tools}]{detail}")
    for err in report.errors:
        lines.append(f"FAIL {err}")
    if report.mode == "check":
        lines.append("RESULT: IN SYNC" if report.ok else "RESULT: OUT OF SYNC")
    elif report.errors:
        lines.append("RESULT: FAILED")
    else:
        lines.append("RESULT: OK")
    return "\n".join(lines)
