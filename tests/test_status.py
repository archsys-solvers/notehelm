"""Unit tests for `notehelm status`."""

from __future__ import annotations

import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from notehelm.cli import main
from notehelm.status import collect_status, format_status


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, check=True)


class NoteHelmStatusTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name) / "TestVault"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _run_cli(self, *args: str) -> tuple[int, str]:
        out = io.StringIO()
        with redirect_stdout(out), redirect_stderr(io.StringIO()):
            code = main(list(args))
        return code, out.getvalue()

    def _init_git_vault(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        _git(self.vault, "init")
        _git(self.vault, "symbolic-ref", "HEAD", "refs/heads/main")
        _git(self.vault, "config", "user.name", "Test")
        _git(self.vault, "config", "user.email", "test@example.com")
        _git(self.vault, "config", "commit.gpgsign", "false")
        _git(self.vault, "add", "-A")
        _git(self.vault, "commit", "-m", "initial vault")

    def test_status_json_reports_git_inbox_agents_and_projects(self) -> None:
        self._init_git_vault()
        self._run_cli("--vault", str(self.vault), "capture", "Check VLAN 60", "--title", "VLAN")

        code, raw = self._run_cli("--vault", str(self.vault), "status", "--json")
        self.assertEqual(code, 0, raw)
        data = json.loads(raw)
        self.assertTrue(data["healthy"])
        self.assertTrue(data["is_git"])
        self.assertEqual(data["branch"], "main")
        self.assertEqual(data["uncommitted"], 1)
        self.assertEqual(data["inbox_count"], 1)
        self.assertEqual(data["agents_total"], 4)
        self.assertEqual(data["agents_in_sync"], 3)
        self.assertEqual(data["agents_out_of_sync"], ["cursor"])
        self.assertEqual(len(data["projects"]), 1)
        self.assertEqual(data["projects"][0]["name"], "Cluster Alpha")

    def test_status_text_is_plain_when_not_a_tty_and_flags_missing_git(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        code, out = self._run_cli("--vault", str(self.vault), "status")
        self.assertEqual(code, 0, out)
        self.assertIn("NoteHelm", out)
        self.assertIn("not a git repo yet", out)
        self.assertIn("Projects", out)
        self.assertIn("Cluster Alpha", out)
        self.assertNotIn("\033[", out)

    def test_status_colors_and_unhealthy_exit_code(self) -> None:
        self._init_git_vault()
        (self.vault / "00 Inbox" / "Bad.md").write_text("See [[Nowhere]]\n", encoding="utf-8")

        status = collect_status(self.vault)
        self.assertFalse(status.healthy)
        colored = format_status(status, color=True)
        self.assertIn("\033[", colored)
        self.assertIn("1 broken links", colored)

        code, _ = self._run_cli("--vault", str(self.vault), "status")
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
