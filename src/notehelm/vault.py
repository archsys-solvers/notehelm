"""Vault discovery, Markdown parsing, search, capture, and context assembly."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

SKIP_DIRS = {".git", ".obsidian", ".trash", "node_modules", "__pycache__"}
WIKILINK_RE = re.compile(r"\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
DATE_LINE_RE = re.compile(r"(?:\*\*(?:Date|Source date|Captured):\*\*|as of)\s*([^)\n]+)", re.IGNORECASE)


@dataclass
class SearchHit:
    rel_path: str
    title: str
    line_no: int
    snippet: str
    source_date: str | None


def resolve_vault(explicit: str | None = None) -> Path:
    """Resolve the local vault path from CLI arg, env var, CWD ancestry, or ~/SecondBrain."""
    if explicit:
        return Path(explicit).expanduser().resolve()
    env = os.environ.get("NOTEHELM_VAULT")
    if env:
        return Path(env).expanduser().resolve()

    cwd = Path.cwd().resolve()
    for candidate in (cwd, *cwd.parents):
        if (candidate / "Organisation.md").is_file() and (candidate / "AGENTS.md").is_file():
            return candidate

    default = Path.home() / "SecondBrain"
    if default.is_dir():
        return default.resolve()
    return cwd


def iter_markdown_files(vault: Path, *, include_templates: bool = True) -> list[Path]:
    """Return sorted Markdown files in the vault, skipping hidden/system directories."""
    files: list[Path] = []
    if not vault.exists():
        return files
    for path in vault.rglob("*.md"):
        rel_parts = path.relative_to(vault).parts
        if any(part in SKIP_DIRS or part.startswith(".") for part in rel_parts[:-1]):
            continue
        if not include_templates and "Templates" in rel_parts:
            continue
        files.append(path)
    files.sort(key=lambda p: p.relative_to(vault).as_posix().lower())
    return files


def strip_code(text: str) -> str:
    """Strip fenced code blocks and inline code spans before parsing wiki-links."""
    return INLINE_CODE_RE.sub("", FENCE_RE.sub("", text))


def extract_wikilinks(text: str) -> list[str]:
    """Return all wiki-link targets outside code blocks and inline code."""
    cleaned = strip_code(text)
    return [m.group(1).strip() for m in WIKILINK_RE.finditer(cleaned) if m.group(1).strip()]


def extract_title(path: Path, text: str) -> str:
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("# "):
            return s[2:].strip()
    return path.stem


def extract_date_hint(text: str) -> str | None:
    match = DATE_LINE_RE.search(text)
    if match:
        val = match.group(1).strip().rstrip(".)")
        if val and val.lower() != "unknown":
            return val
    return None


def slugify_filename(raw: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "", raw).strip()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned[:90] or "Quick capture"


def unique_note_path(folder: Path, title: str) -> Path:
    """Never overwrite an existing note: append a counter suffix if needed."""
    base = slugify_filename(title)
    candidate = folder / f"{base}.md"
    idx = 2
    while candidate.exists():
        candidate = folder / f"{base} ({idx}).md"
        idx += 1
    return candidate


def capture_to_inbox(
    vault: Path,
    content: str,
    *,
    title: str | None = None,
    source: str | None = None,
    source_date: str | None = None,
) -> Path:
    """Create a new timestamped note in `00 Inbox/` without overwriting anything."""
    inbox = vault / "00 Inbox"
    inbox.mkdir(parents=True, exist_ok=True)

    now = datetime.now(timezone.utc)
    capture_date = now.strftime("%d %b %Y, %H:%M UTC")
    note_title = title.strip() if title and title.strip() else content.strip().splitlines()[0][:64]
    path = unique_note_path(inbox, note_title)

    origin = source.strip() if source and source.strip() else "manual capture"
    src_date = source_date.strip() if source_date and source_date.strip() else "unknown"
    body = (
        f"# {note_title}\n\n"
        f"**Origin:** {origin}\n"
        f"**Source date:** {src_date}\n"
        f"**Captured:** {capture_date}\n\n"
        f"## Content\n{content.strip()}\n"
    )
    path.write_text(body, encoding="utf-8")
    return path


def search_vault(vault: Path, query: str, *, limit: int = 20) -> list[SearchHit]:
    """Search filenames, titles, and content across all vault Markdown notes."""
    terms = [t.casefold() for t in query.strip().split() if t.strip()]
    if not terms:
        return []

    hits: list[tuple[int, SearchHit]] = []
    for path in iter_markdown_files(vault, include_templates=False):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        rel = path.relative_to(vault).as_posix()
        title = extract_title(path, text)
        haystack = f"{rel}\n{text}".casefold()
        if not all(term in haystack for term in terms):
            continue

        score = 0
        rel_low = rel.casefold()
        title_low = title.casefold()
        for term in terms:
            if term in title_low:
                score += 6
            if term in rel_low:
                score += 4

        line_no = 1
        snippet = title
        for idx, line in enumerate(text.splitlines(), start=1):
            low = line.casefold()
            if any(term in low for term in terms):
                line_no = idx
                snippet = line.strip()[:140]
                score += 2
                break

        hits.append(
            (
                score,
                SearchHit(
                    rel_path=rel,
                    title=title,
                    line_no=line_no,
                    snippet=snippet,
                    source_date=extract_date_hint(text),
                ),
            )
        )

    hits.sort(key=lambda pair: (-pair[0], pair[1].rel_path.lower()))
    return [hit for _, hit in hits[:limit]]


def find_project_hub(vault: Path, query: str) -> Path | None:
    """Locate a project hub in `10 Projects/` by exact stem or case-insensitive substring."""
    projects_dir = vault / "10 Projects"
    if not projects_dir.is_dir():
        return None
    needle = query.strip().casefold()
    if not needle:
        return None
    candidates = sorted(projects_dir.glob("*.md"), key=lambda p: p.name.lower())
    for p in candidates:
        if p.stem.casefold() == needle:
            return p
    for p in candidates:
        if needle in p.stem.casefold():
            return p
    return None


def build_note_index(vault: Path) -> dict[str, Path]:
    """Map casefolded note stems to their paths."""
    index: dict[str, Path] = {}
    for p in iter_markdown_files(vault, include_templates=True):
        index.setdefault(p.stem.casefold(), p)
    return index


def build_project_context(vault: Path, project_query: str) -> dict[str, object] | None:
    """Assemble a concise, cited context pack from a project hub and its linked notes."""
    hub = find_project_hub(vault, project_query)
    if hub is None:
        return None

    hub_text = hub.read_text(encoding="utf-8")
    index = build_note_index(vault)
    linked_notes: list[dict[str, str]] = []
    seen: set[str] = {hub.stem.casefold()}

    for target in extract_wikilinks(hub_text):
        key = target.casefold()
        if key in seen or key not in index:
            continue
        seen.add(key)
        note_path = index[key]
        try:
            note_text = note_path.read_text(encoding="utf-8")
        except OSError:
            continue
        linked_notes.append(
            {
                "path": note_path.relative_to(vault).as_posix(),
                "title": extract_title(note_path, note_text),
                "content": note_text.strip(),
            }
        )

    return {
        "project": hub.stem,
        "hub_path": hub.relative_to(vault).as_posix(),
        "hub_content": hub_text.strip(),
        "linked_notes": linked_notes,
    }


def format_context_markdown(ctx: dict[str, object]) -> str:
    """Render a project context pack as clean Markdown suitable for any AI agent."""
    lines = [
        f"# Context Pack: {ctx['project']}",
        f"Source hub: `{ctx['hub_path']}`",
        "",
        str(ctx["hub_content"]),
    ]
    linked: Iterable[dict[str, str]] = ctx["linked_notes"]  # type: ignore[assignment]
    linked_list = list(linked)
    if linked_list:
        lines.extend(["", "---", "", "## Linked Supporting Notes"])
        for note in linked_list:
            lines.extend(["", f"### `{note['path']}`", "", note["content"]])
    return "\n".join(lines).rstrip() + "\n"
