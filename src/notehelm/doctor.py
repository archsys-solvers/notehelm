"""Vault health checks: broken wiki-links, secret scanner, .gitignore, and GitHub visibility."""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .vault import extract_wikilinks, iter_markdown_files

REQUIRED_IGNORES = (".obsidian/", ".trash/", ".env", "*.key", "*.pem", "Access-local.md")

SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("OpenAI/Anthropic key", re.compile(r"\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{24,}\b")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("Inline password", re.compile(r"(?i)\bpassword\s*[:=]\s*['\"]?[^\s'\"]{6,}")),
    ("IBAN number", re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}\b")),
)


@dataclass
class SecretFinding:
    rel_path: str
    line_no: int
    kind: str
    redacted: str


@dataclass
class BrokenLink:
    rel_path: str
    target: str


@dataclass
class DoctorReport:
    vault: str
    note_count: int
    broken_links: list[BrokenLink] = field(default_factory=list)
    secret_findings: list[SecretFinding] = field(default_factory=list)
    missing_ignores: list[str] = field(default_factory=list)
    tracked_sensitive: list[str] = field(default_factory=list)
    remote_repo: str | None = None
    remote_visibility: str | None = None
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        public_fail = self.remote_visibility is not None and self.remote_visibility != "PRIVATE"
        return not (
            self.broken_links
            or self.secret_findings
            or self.missing_ignores
            or self.tracked_sensitive
            or public_fail
        )

    def to_dict(self) -> dict[str, object]:
        return {
            "ok": self.ok,
            "vault": self.vault,
            "note_count": self.note_count,
            "broken_links": [{"path": b.rel_path, "target": b.target} for b in self.broken_links],
            "secret_findings": [
                {"path": s.rel_path, "line": s.line_no, "kind": s.kind, "redacted": s.redacted}
                for s in self.secret_findings
            ],
            "missing_ignores": self.missing_ignores,
            "tracked_sensitive": self.tracked_sensitive,
            "remote_repo": self.remote_repo,
            "remote_visibility": self.remote_visibility,
            "warnings": self.warnings,
        }


def _redact(raw: str) -> str:
    if len(raw) <= 8:
        return "***"
    return f"{raw[:4]}...{raw[-2:]}"


def is_sensitive_path(rel_path: str) -> bool:
    """Return True if a vault-relative path matches local-only or secret files."""
    norm = rel_path.replace("\\", "/").lstrip("./")
    parts = [part for part in norm.split("/") if part]
    if not parts:
        return False
    name = parts[-1]
    lower = name.lower()
    if any(part in (".obsidian", ".trash") for part in parts[:-1]):
        return True
    if name in (".obsidian", ".trash", "Access-local.md"):
        return True
    if lower == ".env" or lower.startswith(".env."):
        return True
    if lower.endswith((".pem", ".key")):
        return True
    if lower.startswith("credentials") and lower.endswith(".json"):
        return True
    return False


def scan_text_for_secrets(rel_path: str, text: str) -> list[SecretFinding]:
    """Scan text line-by-line for common secret patterns and return redacted findings."""
    findings: list[SecretFinding] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        for kind, pattern in SECRET_PATTERNS:
            match = pattern.search(line)
            if match:
                findings.append(
                    SecretFinding(
                        rel_path=rel_path,
                        line_no=line_no,
                        kind=kind,
                        redacted=_redact(match.group(0)),
                    )
                )
    return findings


def _git(vault: Path, *args: str) -> subprocess.CompletedProcess[str] | None:
    try:
        return subprocess.run(
            ["git", "-C", str(vault), "-c", "core.quotepath=false", *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


def parse_github_slug(remote_url: str) -> str | None:
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", remote_url.strip())
    return m.group(1) if m else None


def check_github_visibility(slug: str) -> tuple[str | None, str | None]:
    """Query GitHub repository visibility via gh CLI; returns (visibility, warning)."""
    try:
        gh_res = subprocess.run(
            ["gh", "repo", "view", slug, "--json", "visibility"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=12,
            check=False,
        )
        if gh_res.returncode == 0:
            info = json.loads(gh_res.stdout)
            return info.get("visibility"), None
        return None, "Could not query GitHub visibility via gh CLI."
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        return None, "gh CLI unavailable for remote visibility check."


def run_doctor(vault: Path, *, check_remote: bool = False, remote_name: str = "origin") -> DoctorReport:
    """Run all local (and optional remote) safety and integrity checks on a vault."""
    all_md = iter_markdown_files(vault, include_templates=True)
    known_stems = {p.stem.casefold() for p in all_md}
    report = DoctorReport(vault=str(vault), note_count=len(all_md))

    # 1. Broken wiki-links (excluding Templates/ placeholders) & secret scan
    for path in all_md:
        rel = path.relative_to(vault).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue

        if not rel.startswith("Templates/"):
            for target in extract_wikilinks(text):
                if target.casefold() not in known_stems:
                    report.broken_links.append(BrokenLink(rel_path=rel, target=target))

        report.secret_findings.extend(scan_text_for_secrets(rel, text))

    # 2. .gitignore checks
    gitignore = vault / ".gitignore"
    if gitignore.is_file():
        patterns = {
            line.strip()
            for line in gitignore.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        }
        for req in REQUIRED_IGNORES:
            if req not in patterns:
                report.missing_ignores.append(req)
    else:
        report.missing_ignores.extend(REQUIRED_IGNORES)

    # 3. Git tracked-file check for sensitive local files
    if (vault / ".git").exists():
        tracked = _git(vault, "ls-files")
        if tracked and tracked.returncode == 0:
            for rel_line in tracked.stdout.splitlines():
                if is_sensitive_path(rel_line):
                    report.tracked_sensitive.append(rel_line)

        if check_remote:
            rem = _git(vault, "remote", "get-url", remote_name)
            if rem and rem.returncode == 0:
                slug = parse_github_slug(rem.stdout)
                if slug:
                    report.remote_repo = slug
                    visibility, warn = check_github_visibility(slug)
                    report.remote_visibility = visibility
                    if warn:
                        report.warnings.append(warn)
    else:
        report.warnings.append("Vault is not a Git repository yet.")

    return report


def format_doctor_report(report: DoctorReport) -> str:
    lines = [
        f"NoteHelm Doctor: {report.vault}",
        f"Notes scanned: {report.note_count}",
    ]
    if report.broken_links:
        lines.append(f"FAIL broken wiki-links ({len(report.broken_links)}):")
        for b in report.broken_links:
            lines.append(f"  - {b.rel_path} -> [[{b.target}]]")
    else:
        lines.append("OK   broken wiki-links: 0")

    if report.secret_findings:
        lines.append(f"FAIL potential secrets ({len(report.secret_findings)}):")
        for s in report.secret_findings:
            lines.append(f"  - {s.rel_path}:{s.line_no} [{s.kind}] ({s.redacted})")
    else:
        lines.append("OK   secret scan: clean")

    if report.missing_ignores:
        lines.append(f"FAIL missing .gitignore entries: {', '.join(report.missing_ignores)}")
    else:
        lines.append("OK   .gitignore rules present")

    if report.tracked_sensitive:
        lines.append(f"FAIL sensitive files tracked in Git: {', '.join(report.tracked_sensitive)}")
    else:
        lines.append("OK   no sensitive files tracked in Git")

    if report.remote_repo:
        status = "OK  " if report.remote_visibility == "PRIVATE" else "FAIL"
        lines.append(f"{status} GitHub remote {report.remote_repo}: visibility={report.remote_visibility}")

    for warn in report.warnings:
        lines.append(f"WARN {warn}")

    lines.append("RESULT: HEALTHY" if report.ok else "RESULT: ISSUES FOUND")
    return "\n".join(lines)
