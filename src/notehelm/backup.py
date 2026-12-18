"""Safe Git backup workflow: doctor checks, status/diff preview, scoped commit, push, and SHA verification."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence

from .doctor import (
    DoctorReport,
    SecretFinding,
    check_github_visibility,
    format_doctor_report,
    is_sensitive_path,
    parse_github_slug,
    run_doctor,
    scan_text_for_secrets,
)

MAX_SCAN_BYTES = 2 * 1024 * 1024
MAX_UNTRACKED_DIFF_LINES = 80
DEFAULT_PREVIEW_DIFF_LINES = 120


@dataclass
class ChangedFile:
    status: str
    path: str
    orig_path: str | None = None

    @property
    def untracked(self) -> bool:
        return self.status == "??"

    @property
    def staged(self) -> bool:
        return len(self.status) >= 1 and self.status[0] not in (" ", "?")

    @property
    def unstaged(self) -> bool:
        return self.untracked or (len(self.status) >= 2 and self.status[1] != " ")

    @property
    def deleted(self) -> bool:
        return "D" in self.status

    @property
    def label(self) -> str:
        if self.untracked or "A" in self.status:
            return "new"
        if "R" in self.status:
            return "renamed"
        if "C" in self.status:
            return "copied"
        if "D" in self.status:
            return "deleted"
        if "M" in self.status:
            return "modified"
        return "changed"

    def to_dict(self) -> dict[str, object]:
        data: dict[str, object] = {
            "status": self.status,
            "label": self.label,
            "path": self.path,
            "staged": self.staged,
            "unstaged": self.unstaged,
        }
        if self.orig_path:
            data["orig_path"] = self.orig_path
        return data


@dataclass
class BackupPlan:
    vault: str
    is_git_repo: bool
    branch: str | None
    remote_name: str
    remote_url: str | None
    doctor: DoctorReport
    all_changes: list[ChangedFile] = field(default_factory=list)
    selected_changes: list[ChangedFile] = field(default_factory=list)
    skipped_changes: list[ChangedFile] = field(default_factory=list)
    missing_paths: list[str] = field(default_factory=list)
    blocked_files: list[str] = field(default_factory=list)
    diff_secret_findings: list[SecretFinding] = field(default_factory=list)
    diff_stat: str = ""
    diff_text: str = ""
    local_head: str | None = None
    remote_head: str | None = None
    ahead_count: int = 0
    behind_count: int = 0
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return (
            self.is_git_repo
            and self.doctor.ok
            and not self.blocked_files
            and not self.diff_secret_findings
            and not self.missing_paths
            and not self.errors
        )

    def to_dict(self) -> dict[str, object]:
        return {
            "ok": self.ok,
            "vault": self.vault,
            "is_git_repo": self.is_git_repo,
            "branch": self.branch,
            "remote_name": self.remote_name,
            "remote_url": self.remote_url,
            "local_head": self.local_head,
            "remote_head": self.remote_head,
            "ahead_count": self.ahead_count,
            "behind_count": self.behind_count,
            "doctor": self.doctor.to_dict(),
            "selected_changes": [c.to_dict() for c in self.selected_changes],
            "skipped_changes": [c.to_dict() for c in self.skipped_changes],
            "missing_paths": self.missing_paths,
            "blocked_files": self.blocked_files,
            "diff_secret_findings": [
                {"path": s.rel_path, "line": s.line_no, "kind": s.kind, "redacted": s.redacted}
                for s in self.diff_secret_findings
            ],
            "diff_stat": self.diff_stat,
            "diff_text": self.diff_text,
            "warnings": self.warnings,
            "errors": self.errors,
        }


@dataclass
class BackupResult:
    plan: BackupPlan
    committed: bool = False
    commit_sha: str | None = None
    commit_message: str | None = None
    committed_files: list[str] = field(default_factory=list)
    pushed: bool = False
    remote_sha_before: str | None = None
    remote_sha_after: str | None = None
    sha_verified: bool | None = None
    remote_visibility_after: str | None = None
    up_to_date: bool = False
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.plan.ok and self.error is None

    def to_dict(self) -> dict[str, object]:
        return {
            "ok": self.ok,
            "committed": self.committed,
            "commit_sha": self.commit_sha,
            "commit_message": self.commit_message,
            "committed_files": self.committed_files,
            "pushed": self.pushed,
            "remote_sha_before": self.remote_sha_before,
            "remote_sha_after": self.remote_sha_after,
            "sha_verified": self.sha_verified,
            "remote_visibility_after": self.remote_visibility_after,
            "up_to_date": self.up_to_date,
            "error": self.error,
            "plan": self.plan.to_dict(),
        }


def _run_git(
    vault: Path,
    *args: str,
    timeout: int = 30,
) -> tuple[subprocess.CompletedProcess[str] | None, str | None]:
    try:
        proc = subprocess.run(
            ["git", "-C", str(vault), "-c", "core.quotepath=false", *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
        return proc, None
    except FileNotFoundError:
        return None, "git command not found on PATH."
    except subprocess.TimeoutExpired:
        return None, f"git {' '.join(args[:2])} timed out after {timeout}s."
    except OSError as exc:
        return None, f"git execution failed: {exc}"


def _parse_porcelain_z(raw: str) -> list[ChangedFile]:
    changes: list[ChangedFile] = []
    tokens = raw.split("\0")
    i = 0
    while i < len(tokens):
        entry = tokens[i]
        if not entry:
            i += 1
            continue
        xy = entry[:2]
        path = entry[3:]
        orig_path: str | None = None
        if "R" in xy or "C" in xy:
            i += 1
            if i < len(tokens):
                orig_path = tokens[i]
        changes.append(ChangedFile(status=xy, path=path, orig_path=orig_path))
        i += 1
    return changes


def _normalize_scope_path(vault: Path, raw: str) -> str | None:
    cleaned = raw.strip()
    if not cleaned:
        return None
    vault_root = vault.resolve()
    candidate = Path(cleaned).expanduser()
    try:
        if candidate.is_absolute():
            rel = candidate.resolve().relative_to(vault_root)
            posix = rel.as_posix()
            return "" if posix == "." else posix.rstrip("/")
        norm_rel = cleaned.replace("\\", "/")
        resolved = (vault_root / norm_rel).resolve()
        rel = resolved.relative_to(vault_root)
        posix = rel.as_posix()
        return "" if posix == "." else posix.rstrip("/")
    except ValueError:
        return None


def _matches_scope(change: ChangedFile, scope: str) -> bool:
    if scope == "":
        return True
    if change.path == scope or change.path.startswith(scope + "/"):
        return True
    if change.orig_path and (change.orig_path == scope or change.orig_path.startswith(scope + "/")):
        return True
    return False


def _git_pathspecs(changes: Sequence[ChangedFile]) -> list[str]:
    paths: list[str] = []
    seen: set[str] = set()
    for c in changes:
        if c.orig_path and c.orig_path not in seen:
            seen.add(c.orig_path)
            paths.append(c.orig_path)
        if c.path not in seen:
            seen.add(c.path)
            paths.append(c.path)
    return paths


def _scan_selected_extra_secrets(vault: Path, changes: Sequence[ChangedFile]) -> list[SecretFinding]:
    """Scan non-markdown (and hidden-dir markdown) selected files for secrets."""
    findings: list[SecretFinding] = []
    for change in changes:
        if change.deleted:
            continue
        file_path = vault / change.path
        if not file_path.is_file():
            continue
        parts = Path(change.path).parts
        in_hidden_dir = any(part.startswith(".") for part in parts[:-1])
        # Regular markdown files were already scanned by run_doctor.
        if change.path.endswith(".md") and not in_hidden_dir:
            continue
        try:
            raw = file_path.read_bytes()
        except OSError:
            continue
        if len(raw) > MAX_SCAN_BYTES or b"\x00" in raw:
            continue
        text = raw.decode("utf-8", errors="replace")
        findings.extend(scan_text_for_secrets(change.path, text))
    return findings


def _build_diff_preview(
    vault: Path,
    selected: Sequence[ChangedFile],
    *,
    has_head: bool,
) -> tuple[str, str]:
    """Build combined diff --stat and unified diff matching exactly what will be committed."""
    if not selected:
        return "", ""

    tracked = [c for c in selected if not c.untracked]
    untracked = [c for c in selected if c.untracked]
    stat_parts: list[str] = []
    diff_parts: list[str] = []

    if tracked:
        specs = _git_pathspecs(tracked)
        if has_head:
            stat_proc, _ = _run_git(vault, "diff", "HEAD", "--stat", "--", *specs)
            if stat_proc and stat_proc.returncode == 0 and stat_proc.stdout.strip():
                stat_parts.append(stat_proc.stdout.rstrip())
            diff_proc, _ = _run_git(vault, "diff", "HEAD", "--", *specs)
            if diff_proc and diff_proc.returncode == 0 and diff_proc.stdout.strip():
                diff_parts.append(diff_proc.stdout.rstrip())
        else:
            stat_proc, _ = _run_git(vault, "diff", "--cached", "--stat", "--", *specs)
            if stat_proc and stat_proc.returncode == 0 and stat_proc.stdout.strip():
                stat_parts.append(stat_proc.stdout.rstrip())
            diff_proc, _ = _run_git(vault, "diff", "--cached", "--", *specs)
            if diff_proc and diff_proc.returncode == 0 and diff_proc.stdout.strip():
                diff_parts.append(diff_proc.stdout.rstrip())
            unstaged_specs = _git_pathspecs([c for c in tracked if c.unstaged])
            if unstaged_specs:
                u_diff, _ = _run_git(vault, "diff", "--", *unstaged_specs)
                if u_diff and u_diff.returncode == 0 and u_diff.stdout.strip():
                    diff_parts.append(u_diff.stdout.rstrip())

    for change in untracked:
        file_path = vault / change.path
        if not file_path.is_file():
            continue
        try:
            raw = file_path.read_bytes()
        except OSError:
            stat_parts.append(f" {change.path} | (unreadable new file)")
            continue
        if b"\x00" in raw:
            stat_parts.append(f" {change.path} | binary ({len(raw)} bytes, new file)")
            diff_parts.append(f"--- /dev/null\n+++ b/{change.path}\nBinary file ({len(raw)} bytes)")
            continue
        lines = raw.decode("utf-8", errors="replace").splitlines()
        line_word = "line" if len(lines) == 1 else "lines"
        stat_parts.append(f" {change.path} | +{len(lines)} {line_word} (new file)")
        header = [f"--- /dev/null", f"+++ b/{change.path}", f"@@ -0,0 +1,{len(lines)} @@"]
        shown = lines[:MAX_UNTRACKED_DIFF_LINES]
        header.extend(f"+{line}" for line in shown)
        if len(lines) > MAX_UNTRACKED_DIFF_LINES:
            header.append(f"... ({len(lines) - MAX_UNTRACKED_DIFF_LINES} more lines)")
        diff_parts.append("\n".join(header))

    return "\n".join(stat_parts).strip(), "\n\n".join(diff_parts).strip()


def _fetch_live_remote_head(
    vault: Path,
    remote_name: str,
    branch: str,
) -> tuple[str | None, str | None]:
    """Query the live remote branch SHA via git ls-remote."""
    ref = f"refs/heads/{branch}"
    proc, err = _run_git(vault, "ls-remote", "--heads", remote_name, ref, timeout=60)
    if err:
        return None, err
    assert proc is not None
    if proc.returncode != 0:
        msg = proc.stderr.strip() or f"git ls-remote failed with code {proc.returncode}"
        return None, msg
    for line in proc.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1] == ref:
            return parts[0], None
    return None, None


def prepare_backup(
    vault: Path,
    *,
    paths: Sequence[str] | None = None,
    remote_name: str = "origin",
    check_remote: bool = True,
) -> BackupPlan:
    """Run doctor, inspect Git status/diff, and build an explicit backup plan without mutating Git."""
    vault = vault.resolve()
    doctor = run_doctor(vault, check_remote=check_remote, remote_name=remote_name)

    plan = BackupPlan(
        vault=str(vault),
        is_git_repo=False,
        branch=None,
        remote_name=remote_name,
        remote_url=None,
        doctor=doctor,
    )

    top_proc, git_err = _run_git(vault, "rev-parse", "--show-toplevel")
    if git_err:
        plan.errors.append(git_err)
        return plan
    assert top_proc is not None
    if top_proc.returncode != 0 or Path(top_proc.stdout.strip()).resolve() != vault:
        plan.errors.append("Vault is not a Git repository root. Run `git init` inside the vault first.")
        return plan
    plan.is_git_repo = True

    # Current branch (works on unborn branches too)
    br_proc, _ = _run_git(vault, "symbolic-ref", "--quiet", "--short", "HEAD")
    if br_proc and br_proc.returncode == 0 and br_proc.stdout.strip():
        plan.branch = br_proc.stdout.strip()
    else:
        plan.warnings.append("HEAD is detached; checkout a branch before pushing.")

    # Local HEAD SHA (None if no commits yet)
    head_proc, _ = _run_git(vault, "rev-parse", "--verify", "HEAD")
    if head_proc and head_proc.returncode == 0:
        plan.local_head = head_proc.stdout.strip()

    # Remote URL and local tracking ref state (offline-safe)
    rem_proc, _ = _run_git(vault, "remote", "get-url", remote_name)
    if rem_proc and rem_proc.returncode == 0 and rem_proc.stdout.strip():
        plan.remote_url = rem_proc.stdout.strip()
        if plan.branch:
            tracking_ref = f"refs/remotes/{remote_name}/{plan.branch}"
            tr_proc, _ = _run_git(vault, "rev-parse", "--verify", tracking_ref)
            if tr_proc and tr_proc.returncode == 0:
                plan.remote_head = tr_proc.stdout.strip()
                if plan.local_head:
                    cnt_proc, _ = _run_git(
                        vault,
                        "rev-list",
                        "--left-right",
                        "--count",
                        f"HEAD...{tracking_ref}",
                    )
                    if cnt_proc and cnt_proc.returncode == 0:
                        bits = cnt_proc.stdout.strip().split()
                        if len(bits) == 2 and bits[0].isdigit() and bits[1].isdigit():
                            plan.ahead_count = int(bits[0])
                            plan.behind_count = int(bits[1])
            elif plan.local_head:
                # Branch exists locally but has no local remote-tracking ref yet.
                cnt_proc, _ = _run_git(vault, "rev-list", "--count", "HEAD")
                if cnt_proc and cnt_proc.returncode == 0 and cnt_proc.stdout.strip().isdigit():
                    plan.ahead_count = int(cnt_proc.stdout.strip())
    else:
        plan.warnings.append(f"Git remote '{remote_name}' is not configured.")

    # Working tree & index status
    st_proc, st_err = _run_git(vault, "status", "--porcelain=v1", "-z", "-uall")
    if st_err or st_proc is None or st_proc.returncode != 0:
        detail = st_err or (st_proc.stderr.strip() if st_proc else "unknown error")
        plan.errors.append(f"Could not read git status: {detail}")
        return plan

    plan.all_changes = _parse_porcelain_z(st_proc.stdout)

    # Filter to approved paths if explicitly provided
    if paths:
        scopes: list[tuple[str, str]] = []
        for raw in paths:
            norm = _normalize_scope_path(vault, raw)
            if norm is None:
                plan.errors.append(f"Path is outside vault: {raw}")
            else:
                scopes.append((raw, norm))

        matched_indices: set[int] = set()
        for raw, norm in scopes:
            found = False
            for idx, change in enumerate(plan.all_changes):
                if _matches_scope(change, norm):
                    matched_indices.add(idx)
                    found = True
            if not found:
                plan.missing_paths.append(raw)

        for idx, change in enumerate(plan.all_changes):
            if idx in matched_indices:
                plan.selected_changes.append(change)
            else:
                plan.skipped_changes.append(change)
    else:
        plan.selected_changes = list(plan.all_changes)

    # Block any sensitive local files from being committed
    for change in plan.selected_changes:
        if is_sensitive_path(change.path) or (change.orig_path and is_sensitive_path(change.orig_path)):
            plan.blocked_files.append(change.path)

    # Scan selected non-markdown / hidden-dir files for secrets
    plan.diff_secret_findings = _scan_selected_extra_secrets(vault, plan.selected_changes)

    # Build diff stat & unified diff for selected scope
    plan.diff_stat, plan.diff_text = _build_diff_preview(
        vault,
        plan.selected_changes,
        has_head=plan.local_head is not None,
    )

    if plan.behind_count > 0:
        plan.warnings.append(
            f"Local branch is behind {remote_name}/{plan.branch} by {plan.behind_count} commit(s); "
            "pull or rebase first (notehelm never force-pushes)."
        )

    return plan


def default_commit_message(file_count: int) -> str:
    return "backup 1 file" if file_count == 1 else f"backup {file_count} files"


def validate_push_preconditions(plan: BackupPlan, *, skip_remote_check: bool = False) -> str | None:
    """Return an error string if pushing is blocked, or None if push preconditions pass."""
    if not plan.branch:
        return "Cannot push from a detached HEAD. Checkout a branch first."
    if not plan.remote_url:
        return f"Git remote '{plan.remote_name}' is not configured."
    if plan.behind_count > 0:
        return (
            f"Remote branch {plan.remote_name}/{plan.branch} is ahead by {plan.behind_count} commit(s). "
            "Pull or rebase first; notehelm never force-pushes."
        )
    slug = parse_github_slug(plan.remote_url)
    if slug and not skip_remote_check:
        if plan.doctor.remote_visibility != "PRIVATE":
            if plan.doctor.remote_visibility is None:
                return (
                    f"Could not verify GitHub remote {slug} is PRIVATE via gh CLI "
                    "(re-run with --skip-remote-check to skip this check)."
                )
            return (
                f"Refusing to push to non-private GitHub remote {slug} "
                f"(visibility={plan.doctor.remote_visibility})."
            )
    return None


def execute_backup(
    plan: BackupPlan,
    *,
    commit: bool = False,
    push: bool = False,
    message: str | None = None,
    skip_remote_check: bool = False,
) -> BackupResult:
    """Commit approved files and/or push to remote with strict safety and SHA verification."""
    result = BackupResult(plan=plan)
    vault = Path(plan.vault)

    if not plan.ok:
        result.error = "Backup blocked by pre-flight checks."
        return result

    if push:
        push_err = validate_push_preconditions(plan, skip_remote_check=skip_remote_check)
        if push_err:
            result.error = push_err
            return result

    # Step 1: Scoped commit (if requested and there are selected changes)
    if commit and plan.selected_changes:
        commit_msg = (message or "").strip() or default_commit_message(len(plan.selected_changes))
        specs = _git_pathspecs(plan.selected_changes)

        if plan.local_head is None:
            # Unborn branch: verify no unrelated files are already staged in the index.
            staged_proc, st_err = _run_git(vault, "diff", "--cached", "--name-only", "-z")
            if st_err or staged_proc is None:
                result.error = st_err or "Could not inspect staged files."
                return result
            staged_files = [p for p in staged_proc.stdout.split("\0") if p]
            allowed = set(specs)
            unrelated = [p for p in staged_files if p not in allowed]
            if unrelated:
                result.error = (
                    "Unrelated files are already staged on an empty branch: "
                    f"{', '.join(unrelated)}. Unstage them or include them."
                )
                return result

            add_proc, add_err = _run_git(vault, "add", "-A", "--", *specs)
            if add_err or add_proc is None or add_proc.returncode != 0:
                detail = add_err or (add_proc.stderr.strip() if add_proc else "git add failed")
                result.error = f"Could not stage selected files: {detail}"
                return result

            cm_proc, cm_err = _run_git(vault, "commit", "-m", commit_msg)
            if cm_err or cm_proc is None or cm_proc.returncode != 0:
                detail = cm_err or (cm_proc.stderr.strip() or cm_proc.stdout.strip() if cm_proc else "git commit failed")
                result.error = f"Commit failed: {detail}"
                return result
        else:
            # Existing history: use intent-to-add for untracked files + `git commit --only`
            # so any unrelated pre-staged files in the index are never included.
            untracked_paths = [c.path for c in plan.selected_changes if c.untracked]
            if untracked_paths:
                add_proc, add_err = _run_git(vault, "add", "-N", "--", *untracked_paths)
                if add_err or add_proc is None or add_proc.returncode != 0:
                    detail = add_err or (add_proc.stderr.strip() if add_proc else "git add -N failed")
                    result.error = f"Could not track new files for commit: {detail}"
                    return result

            cm_proc, cm_err = _run_git(vault, "commit", "--only", "-m", commit_msg, "--", *specs)
            if cm_err or cm_proc is None or cm_proc.returncode != 0:
                if untracked_paths:
                    _run_git(vault, "reset", "--", *untracked_paths)
                detail = cm_err or (cm_proc.stderr.strip() or cm_proc.stdout.strip() if cm_proc else "git commit failed")
                result.error = f"Commit failed: {detail}"
                return result

        head_proc, head_err = _run_git(vault, "rev-parse", "HEAD")
        if head_err or head_proc is None or head_proc.returncode != 0:
            result.error = head_err or "Could not read commit SHA after committing."
            return result

        result.committed = True
        result.commit_sha = head_proc.stdout.strip()
        result.commit_message = commit_msg

        files_proc, _ = _run_git(vault, "show", "--name-only", "--format=", "HEAD")
        if files_proc and files_proc.returncode == 0:
            result.committed_files = [line.strip() for line in files_proc.stdout.splitlines() if line.strip()]

    # Step 2: Push (never force-push) and verify remote SHA + GitHub privacy
    if push:
        assert plan.branch is not None
        assert plan.remote_url is not None

        head_proc, head_err = _run_git(vault, "rev-parse", "--verify", "HEAD")
        if head_err or head_proc is None or head_proc.returncode != 0:
            result.error = "No commits exist on this branch yet. Commit files before pushing."
            return result
        local_sha = head_proc.stdout.strip()
        if result.commit_sha is None:
            result.commit_sha = local_sha

        remote_before, ls_err = _fetch_live_remote_head(vault, plan.remote_name, plan.branch)
        if ls_err:
            result.error = f"Could not query remote '{plan.remote_name}': {ls_err}"
            return result
        result.remote_sha_before = remote_before

        if remote_before == local_sha:
            result.remote_sha_after = remote_before
            result.sha_verified = True
            result.up_to_date = not result.committed
            return result

        # Determine if upstream is already set; never pass force flags.
        up_proc, _ = _run_git(vault, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
        refspec = f"refs/heads/{plan.branch}:refs/heads/{plan.branch}"
        push_args = ["push", plan.remote_name, refspec]
        if up_proc is None or up_proc.returncode != 0:
            push_args = ["push", "--set-upstream", plan.remote_name, refspec]

        push_proc, push_err = _run_git(vault, *push_args, timeout=60)
        if push_err or push_proc is None or push_proc.returncode != 0:
            detail = push_err or (push_proc.stderr.strip() or push_proc.stdout.strip() if push_proc else "git push failed")
            result.error = f"Push failed (notehelm never force-pushes): {detail}"
            return result

        result.pushed = True

        # Verify live remote SHA matches local HEAD
        remote_after, after_err = _fetch_live_remote_head(vault, plan.remote_name, plan.branch)
        if after_err:
            result.error = f"Pushed, but could not verify remote SHA: {after_err}"
            return result
        result.remote_sha_after = remote_after
        result.sha_verified = remote_after == local_sha
        if not result.sha_verified:
            result.error = f"Remote SHA mismatch after push: local={local_sha}, remote={remote_after}"
            return result

        # Re-verify GitHub repository visibility after push
        slug = parse_github_slug(plan.remote_url)
        if slug and not skip_remote_check:
            visibility, warn = check_github_visibility(slug)
            result.remote_visibility_after = visibility
            if visibility is not None and visibility != "PRIVATE":
                result.error = f"GitHub remote {slug} visibility is {visibility}, expected PRIVATE."
                return result
            if warn:
                plan.warnings.append(warn)
    elif commit and not plan.selected_changes:
        result.up_to_date = True

    return result


def _short_sha(sha: str | None) -> str:
    return sha[:7] if sha else "none"


def format_backup_plan(plan: BackupPlan, *, full_diff: bool = False) -> str:
    """Format a clear, human-readable preview of doctor checks, git status, and diff."""
    lines = [
        f"NoteHelm Backup Preview: {plan.vault}",
        f"Branch: {plan.branch or '(detached)'}  Local HEAD: {_short_sha(plan.local_head)}",
    ]
    if plan.remote_url:
        sync_note = ""
        if plan.remote_head:
            sync_note = f"  Remote HEAD: {_short_sha(plan.remote_head)}"
            if plan.ahead_count or plan.behind_count:
                sync_note += f" (ahead {plan.ahead_count}, behind {plan.behind_count})"
        elif plan.ahead_count:
            sync_note = f"  (unpushed: {plan.ahead_count} commit(s))"
        lines.append(f"Remote: {plan.remote_name} -> {plan.remote_url}{sync_note}")

    lines.append("")
    lines.append(format_doctor_report(plan.doctor))

    if plan.errors:
        lines.append("")
        lines.append("FAIL backup checks:")
        for err in plan.errors:
            lines.append(f"  - {err}")

    if plan.missing_paths:
        lines.append("")
        lines.append("FAIL requested path(s) have no changes:")
        for missing in plan.missing_paths:
            lines.append(f"  - {missing}")

    if plan.blocked_files:
        lines.append("")
        lines.append("FAIL sensitive file(s) blocked from backup:")
        for blocked in plan.blocked_files:
            lines.append(f"  - {blocked}")

    if plan.diff_secret_findings:
        lines.append("")
        lines.append(f"FAIL potential secrets in changed files ({len(plan.diff_secret_findings)}):")
        for finding in plan.diff_secret_findings:
            lines.append(f"  - {finding.rel_path}:{finding.line_no} [{finding.kind}] ({finding.redacted})")

    lines.append("")
    if plan.selected_changes:
        lines.append(f"Files to back up ({len(plan.selected_changes)}):")
        for change in plan.selected_changes:
            if change.orig_path:
                lines.append(f"  [{change.status}] {change.orig_path} -> {change.path}")
            else:
                lines.append(f"  [{change.status}] {change.path}")
    else:
        lines.append("Files to back up: none (working tree clean)")

    if plan.skipped_changes:
        lines.append("")
        lines.append(f"Skipped (outside approved paths, {len(plan.skipped_changes)}):")
        for change in plan.skipped_changes:
            lines.append(f"  [{change.status}] {change.path}")

    if plan.diff_stat:
        lines.append("")
        lines.append("Diff summary:")
        lines.append(plan.diff_stat)

    if plan.diff_text:
        lines.append("")
        lines.append("Diff preview:")
        diff_lines = plan.diff_text.splitlines()
        if not full_diff and len(diff_lines) > DEFAULT_PREVIEW_DIFF_LINES:
            lines.extend(diff_lines[:DEFAULT_PREVIEW_DIFF_LINES])
            remaining = len(diff_lines) - DEFAULT_PREVIEW_DIFF_LINES
            lines.append(f"... ({remaining} more lines; pass --diff to show full diff)")
        else:
            lines.extend(diff_lines)

    for warn in plan.warnings:
        lines.append(f"WARN {warn}")

    return "\n".join(lines)


def format_backup_result(result: BackupResult) -> str:
    lines: list[str] = []
    if result.committed:
        count = len(result.committed_files) or len(result.plan.selected_changes)
        lines.append(
            f"OK   committed {count} file(s) at {_short_sha(result.commit_sha)}: {result.commit_message}"
        )
    if result.pushed:
        lines.append(
            f"OK   pushed {result.plan.branch} to {result.plan.remote_name}"
        )
    if result.sha_verified is True:
        lines.append(f"OK   local and remote SHA match: {_short_sha(result.remote_sha_after)}")
    if result.remote_visibility_after == "PRIVATE":
        slug = parse_github_slug(result.plan.remote_url or "")
        lines.append(f"OK   GitHub remote {slug} verified PRIVATE")
    if result.up_to_date and not result.committed and not result.pushed:
        if result.plan.all_changes:
            n = len(result.plan.all_changes)
            lines.append(
                f"OK   remote already matches HEAD ({_short_sha(result.commit_sha)}), "
                f"but {n} uncommitted file(s) remain. Pass --commit to commit them."
            )
        else:
            lines.append("OK   already up to date (nothing to commit or push).")
    if result.error:
        lines.append(f"FAIL {result.error}")
    return "\n".join(lines)
