"""Unit tests for NoteHelm safe Git backup (`notehelm backup`)."""

from __future__ import annotations

import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from notehelm.backup import execute_backup, prepare_backup
from notehelm.cli import main


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        ["git", "-C", str(cwd), "-c", "core.quotepath=false", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {proc.stderr or proc.stdout}")
    return proc


class NoteHelmBackupTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.vault = self.root / "TestVault"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _run_cli(self, *args: str) -> tuple[int, str, str]:
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(list(args))
        return code, out.getvalue(), err.getvalue()

    def _init_git_vault(self, *, with_initial_commit: bool = True, with_remote: bool = False) -> Path | None:
        code, _, _ = self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        self.assertEqual(code, 0)
        _git(self.vault, "init")
        _git(self.vault, "symbolic-ref", "HEAD", "refs/heads/main")
        _git(self.vault, "config", "user.name", "Test User")
        _git(self.vault, "config", "user.email", "test@example.com")
        _git(self.vault, "config", "commit.gpgsign", "false")

        remote_path: Path | None = None
        if with_remote:
            remote_path = self.root / "remote.git"
            remote_path.mkdir()
            _git(remote_path, "init", "--bare")
            _git(remote_path, "symbolic-ref", "HEAD", "refs/heads/main")
            _git(self.vault, "remote", "add", "origin", str(remote_path))

        if with_initial_commit:
            _git(self.vault, "add", "-A")
            _git(self.vault, "commit", "-m", "initial vault")
            if with_remote:
                _git(self.vault, "push", "-u", "origin", "main")
        return remote_path

    def test_backup_fails_when_vault_is_not_git_repo(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        code, out, _ = self._run_cli("--vault", str(self.vault), "backup")
        self.assertEqual(code, 1)
        self.assertIn("not a Git repository root", out)

    def test_backup_preview_is_read_only_and_shows_status_and_diff(self) -> None:
        self._init_git_vault()
        hub = self.vault / "10 Projects" / "Cluster Alpha.md"
        hub.write_text(hub.read_text(encoding="utf-8") + "\n- Checked VLAN 60\n", encoding="utf-8")
        new_note = self.vault / "00 Inbox" / "Quick note.md"
        new_note.write_text("# Quick note\n\nSaved from test.\n", encoding="utf-8")

        head_before = _git(self.vault, "rev-parse", "HEAD").stdout.strip()
        code, out, _ = self._run_cli("--vault", str(self.vault), "backup")
        self.assertEqual(code, 0)
        self.assertIn("NoteHelm Backup Preview", out)
        self.assertIn("10 Projects/Cluster Alpha.md", out)
        self.assertIn("00 Inbox/Quick note.md", out)
        self.assertIn("+- Checked VLAN 60", out)
        self.assertIn("Preview only.", out)

        # Must not commit or stage anything in preview mode
        self.assertEqual(_git(self.vault, "rev-parse", "HEAD").stdout.strip(), head_before)
        self.assertEqual(_git(self.vault, "diff", "--cached", "--name-only").stdout.strip(), "")

        code_json, raw_json, _ = self._run_cli("--vault", str(self.vault), "backup", "--json")
        self.assertEqual(code_json, 0)
        payload = json.loads(raw_json)
        self.assertTrue(payload["ok"])
        self.assertEqual(len(payload["selected_changes"]), 2)

    def test_backup_scoped_commit_excludes_unrelated_and_prestaged_files(self) -> None:
        self._init_git_vault()
        hub = self.vault / "10 Projects" / "Cluster Alpha.md"
        hub.write_text(hub.read_text(encoding="utf-8") + "\n- Approved edit\n", encoding="utf-8")

        approved_new = self.vault / "00 Inbox" / "Approved.md"
        approved_new.write_text("# Approved\n\nReady.\n", encoding="utf-8")

        prestaged = self.vault / "00 Inbox" / "Prestaged.md"
        prestaged.write_text("# Prestaged\n\nDo not include.\n", encoding="utf-8")
        _git(self.vault, "add", "00 Inbox/Prestaged.md")

        unrelated_draft = self.vault / "00 Inbox" / "Draft.md"
        unrelated_draft.write_text("# Draft\n\nLeave untracked.\n", encoding="utf-8")

        code, out, _ = self._run_cli(
            "--vault",
            str(self.vault),
            "backup",
            "--commit",
            "--yes",
            "-m",
            "update cluster alpha",
            "10 Projects/Cluster Alpha.md",
            "00 Inbox/Approved.md",
        )
        self.assertEqual(code, 0, out)
        self.assertIn("Skipped (outside approved paths, 2)", out)
        self.assertIn("committed 2 file(s)", out)

        committed = set(_git(self.vault, "show", "--name-only", "--format=", "HEAD").stdout.splitlines())
        self.assertEqual(committed, {"10 Projects/Cluster Alpha.md", "00 Inbox/Approved.md"})

        # Unrelated pre-staged file must remain staged; draft must remain untracked
        remaining_status = _git(self.vault, "status", "--porcelain=v1", "-z", "-uall").stdout.split("\0")
        self.assertIn("A  00 Inbox/Prestaged.md", remaining_status)
        self.assertIn("?? 00 Inbox/Draft.md", remaining_status)

    def test_backup_commit_and_push_verifies_local_and_remote_sha(self) -> None:
        remote_path = self._init_git_vault(with_initial_commit=True, with_remote=True)
        assert remote_path is not None

        hub = self.vault / "10 Projects" / "Cluster Alpha.md"
        hub.write_text(hub.read_text(encoding="utf-8") + "\n- Pushed update\n", encoding="utf-8")

        code, raw, err = self._run_cli(
            "--vault",
            str(self.vault),
            "backup",
            "--commit",
            "--push",
            "--yes",
            "-m",
            "sync cluster alpha",
            "--json",
        )
        self.assertEqual(code, 0, raw + err)
        data = json.loads(raw)
        self.assertTrue(data["ok"])
        self.assertTrue(data["committed"])
        self.assertTrue(data["pushed"])
        self.assertTrue(data["sha_verified"])
        self.assertEqual(data["commit_sha"], data["remote_sha_after"])

        bare_sha = _git(remote_path, "rev-parse", "refs/heads/main").stdout.strip()
        self.assertEqual(data["commit_sha"], bare_sha)

    def test_backup_never_force_pushes_when_remote_diverges(self) -> None:
        remote_path = self._init_git_vault(with_initial_commit=True, with_remote=True)
        assert remote_path is not None

        # Push a competing commit from another clone
        other = self.root / "OtherClone"
        _git(self.root, "clone", str(remote_path), str(other))
        _git(other, "config", "user.name", "Other User")
        _git(other, "config", "user.email", "other@example.com")
        _git(other, "config", "commit.gpgsign", "false")
        (other / "00 Inbox").mkdir(parents=True, exist_ok=True)
        (other / "00 Inbox" / "Remote note.md").write_text("# Remote note\n", encoding="utf-8")
        _git(other, "add", "00 Inbox/Remote note.md")
        _git(other, "commit", "-m", "remote change")
        _git(other, "push", "origin", "main")
        remote_sha_before = _git(remote_path, "rev-parse", "refs/heads/main").stdout.strip()

        # Make a diverging local commit in vault
        (self.vault / "00 Inbox" / "Local note.md").write_text("# Local note\n", encoding="utf-8")
        _git(self.vault, "add", "00 Inbox/Local note.md")
        _git(self.vault, "commit", "-m", "local change")

        code, out, _ = self._run_cli("--vault", str(self.vault), "backup", "--push", "--yes")
        self.assertEqual(code, 1)
        self.assertIn("never force-pushes", out)
        # Remote must remain untouched
        self.assertEqual(_git(remote_path, "rev-parse", "refs/heads/main").stdout.strip(), remote_sha_before)

    def test_backup_blocks_broken_links_secrets_and_sensitive_files(self) -> None:
        self._init_git_vault()
        head_before = _git(self.vault, "rev-parse", "HEAD").stdout.strip()

        # 1. Broken wiki-link blocks backup
        bad_md = self.vault / "00 Inbox" / "Broken.md"
        bad_md.write_text("See [[Does Not Exist]]\n", encoding="utf-8")
        code, out, _ = self._run_cli("--vault", str(self.vault), "backup", "--commit", "--yes", "-m", "bad")
        self.assertEqual(code, 1)
        self.assertIn("Backup blocked", out)
        self.assertEqual(_git(self.vault, "rev-parse", "HEAD").stdout.strip(), head_before)
        bad_md.unlink()

        # 2. Secret in non-markdown file blocks backup
        fake_key = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4"
        secret_txt = self.vault / "00 Inbox" / "dump.txt"
        secret_txt.write_text(f"token={fake_key}\n", encoding="utf-8")
        plan = prepare_backup(self.vault)
        self.assertFalse(plan.ok)
        self.assertEqual(len(plan.diff_secret_findings), 1)
        self.assertNotIn(fake_key, plan.diff_secret_findings[0].redacted)
        secret_txt.unlink()

        # 3. Sensitive file (even if force-added) blocks backup
        _git(self.vault, "add", "-f", "Access-local.md")
        plan2 = prepare_backup(self.vault)
        self.assertFalse(plan2.ok)
        self.assertIn("Access-local.md", plan2.blocked_files)

    def test_backup_blocks_non_private_or_unverified_github_remote(self) -> None:
        self._init_git_vault()
        _git(self.vault, "remote", "add", "origin", "https://github.com/example/my-second-brain.git")

        with mock.patch("notehelm.doctor.check_github_visibility", return_value=("PUBLIC", None)):
            plan = prepare_backup(self.vault, check_remote=True)
            self.assertFalse(plan.ok)
            self.assertEqual(plan.doctor.remote_visibility, "PUBLIC")
            res = execute_backup(plan, push=True)
            self.assertFalse(res.ok)

        with mock.patch(
            "notehelm.doctor.check_github_visibility",
            return_value=(None, "gh CLI unavailable for remote visibility check."),
        ):
            plan_unverified = prepare_backup(self.vault, check_remote=True)
            self.assertTrue(plan_unverified.ok)  # preview succeeds with warning
            res_push = execute_backup(plan_unverified, push=True, skip_remote_check=False)
            self.assertFalse(res_push.ok)
            self.assertIn("Could not verify GitHub remote", res_push.error or "")

    def test_backup_refuses_non_interactive_without_yes(self) -> None:
        self._init_git_vault()
        (self.vault / "00 Inbox" / "Note.md").write_text("# Note\n", encoding="utf-8")
        head_before = _git(self.vault, "rev-parse", "HEAD").stdout.strip()

        with mock.patch("sys.stdin.isatty", return_value=False):
            code, _, err = self._run_cli("--vault", str(self.vault), "backup", "--commit", "-m", "note")
        self.assertEqual(code, 1)
        self.assertIn("without --yes", err)
        self.assertEqual(_git(self.vault, "rev-parse", "HEAD").stdout.strip(), head_before)

    def test_backup_handles_unborn_branch_and_scoped_initial_commit(self) -> None:
        self._init_git_vault(with_initial_commit=False)

        # Pre-stage an unrelated file on unborn branch -> must refuse partial commit
        _git(self.vault, "add", "Organisation.md")
        code_refuse, out_refuse, _ = self._run_cli(
            "--vault",
            str(self.vault),
            "backup",
            "--commit",
            "--yes",
            "-m",
            "first commit",
            "Start Here.md",
        )
        self.assertEqual(code_refuse, 1)
        self.assertIn("Unrelated files are already staged", out_refuse)

        # Unstage Organisation.md, then scoped initial commit succeeds
        _git(self.vault, "reset")
        code_ok, out_ok, _ = self._run_cli(
            "--vault",
            str(self.vault),
            "backup",
            "--commit",
            "--yes",
            "-m",
            "first commit",
            "Start Here.md",
        )
        self.assertEqual(code_ok, 0, out_ok)
        committed = _git(self.vault, "show", "--name-only", "--format=", "HEAD").stdout.splitlines()
        self.assertEqual(committed, ["Start Here.md"])

    def test_backup_handles_scoped_rename_and_delete(self) -> None:
        self._init_git_vault()
        old_note = self.vault / "00 Inbox" / "Old Name.md"
        old_note.write_text("# Old Name\n\nBody.\n", encoding="utf-8")
        drop_note = self.vault / "00 Inbox" / "Drop Me.md"
        drop_note.write_text("# Drop Me\n", encoding="utf-8")
        _git(self.vault, "add", "00 Inbox/Old Name.md", "00 Inbox/Drop Me.md")
        _git(self.vault, "commit", "-m", "add sample notes")

        # Rename one, delete one, and leave an unrelated file dirty
        _git(self.vault, "mv", "00 Inbox/Old Name.md", "00 Inbox/New Name.md")
        drop_note.unlink()
        (self.vault / "00 Inbox" / "Keep Dirty.md").write_text("# Keep Dirty\n", encoding="utf-8")

        code, out, _ = self._run_cli(
            "--vault",
            str(self.vault),
            "backup",
            "--commit",
            "--yes",
            "-m",
            "rename and clean up",
            "00 Inbox/New Name.md",
            "00 Inbox/Drop Me.md",
        )
        self.assertEqual(code, 0, out)
        self.assertTrue((self.vault / "00 Inbox" / "New Name.md").is_file())
        self.assertFalse(drop_note.exists())
        remaining = [item for item in _git(self.vault, "status", "--porcelain=v1", "-z", "-uall").stdout.split("\0") if item]
        self.assertEqual(remaining, ["?? 00 Inbox/Keep Dirty.md"])

    def test_backup_cli_flag_and_path_validation(self) -> None:
        self._init_git_vault()
        code_msg, _, err_msg = self._run_cli("--vault", str(self.vault), "backup", "-m", "oops")
        self.assertEqual(code_msg, 2)
        self.assertIn("--message requires --commit", err_msg)

        code_paths, _, err_paths = self._run_cli(
            "--vault", str(self.vault), "backup", "--push", "Start Here.md"
        )
        self.assertEqual(code_paths, 2)
        self.assertIn("requires --commit", err_paths)

        code_missing, out_missing, _ = self._run_cli(
            "--vault", str(self.vault), "backup", "10 Projects/Missing.md"
        )
        self.assertEqual(code_missing, 1)
        self.assertIn("requested path(s) have no changes", out_missing)

        code_escape, out_escape, _ = self._run_cli(
            "--vault", str(self.vault), "backup", "../outside.md"
        )
        self.assertEqual(code_escape, 1)
        self.assertIn("Path is outside vault", out_escape)


if __name__ == "__main__":
    unittest.main()
