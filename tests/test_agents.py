"""Unit tests for `notehelm agents sync`."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from notehelm.cli import main


class NoteHelmAgentsSyncTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name) / "TestVault"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _run_cli(self, *args: str) -> tuple[int, str, str]:
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_agents_sync_creates_missing_cursor_rule_and_checks_in_sync(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        cursor_rule = self.vault / ".cursor" / "rules" / "second-brain.mdc"
        self.assertFalse(cursor_rule.exists())

        # Check mode reports missing before sync
        code_before, raw_before, _ = self._run_cli("--vault", str(self.vault), "agents", "sync", "--check", "--json")
        self.assertEqual(code_before, 1)
        data_before = json.loads(raw_before)
        self.assertFalse(data_before["ok"])
        by_target = {item["target"]: item["action"] for item in data_before["items"]}
        self.assertEqual(by_target["agents"], "in_sync")
        self.assertEqual(by_target["claude"], "in_sync")
        self.assertEqual(by_target["gemini"], "in_sync")
        self.assertEqual(by_target["cursor"], "missing")

        # Dry run must not write the file
        code_dry, out_dry, _ = self._run_cli("--vault", str(self.vault), "agents", "sync", "--dry-run")
        self.assertEqual(code_dry, 0)
        self.assertIn("would write template", out_dry)
        self.assertFalse(cursor_rule.exists())

        # Real sync writes Cursor rule and leaves others in_sync
        code_sync, raw_sync, _ = self._run_cli("--vault", str(self.vault), "agents", "sync", "--json")
        self.assertEqual(code_sync, 0)
        self.assertTrue(cursor_rule.is_file())
        sync_actions = {item["target"]: item["action"] for item in json.loads(raw_sync)["items"]}
        self.assertEqual(sync_actions["cursor"], "created")
        self.assertEqual(sync_actions["agents"], "in_sync")

        # Check mode now passes
        code_after, out_after, _ = self._run_cli("--vault", str(self.vault), "agents", "sync", "--check")
        self.assertEqual(code_after, 0)
        self.assertIn("RESULT: IN SYNC", out_after)

    def test_agents_sync_preserves_custom_files_unless_force(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        agents_md = self.vault / "AGENTS.md"
        agents_md.write_text("# Custom agent rules\n\n1. Stay safe.\n", encoding="utf-8")

        # Default sync must skip customized file
        code_skip, raw_skip, _ = self._run_cli("--vault", str(self.vault), "agents", "sync", "--json")
        self.assertEqual(code_skip, 0)
        actions = {item["target"]: item["action"] for item in json.loads(raw_skip)["items"]}
        self.assertEqual(actions["agents"], "skipped")
        self.assertIn("Custom agent rules", agents_md.read_text(encoding="utf-8"))

        # Check mode flags drifted file
        code_check, raw_check, _ = self._run_cli("--vault", str(self.vault), "agents", "sync", "--check", "--json")
        self.assertEqual(code_check, 1)
        check_actions = {item["target"]: item["action"] for item in json.loads(raw_check)["items"]}
        self.assertEqual(check_actions["agents"], "drifted")

        # --force overwrites back to template
        code_force, raw_force, _ = self._run_cli(
            "--vault", str(self.vault), "agents", "sync", "--force", "--targets", "agents", "--json"
        )
        self.assertEqual(code_force, 0)
        force_actions = {item["target"]: item["action"] for item in json.loads(raw_force)["items"]}
        self.assertEqual(force_actions, {"agents": "updated"})
        self.assertIn("Working rules for AI agents", agents_md.read_text(encoding="utf-8"))

    def test_agents_sync_handles_crlf_and_validation(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        claude_md = self.vault / "CLAUDE.md"
        claude_md.write_bytes(claude_md.read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8"))

        code_crlf, _, _ = self._run_cli(
            "--vault", str(self.vault), "agents", "sync", "--check", "--targets", "claude"
        )
        self.assertEqual(code_crlf, 0)

        code_bad_target, out_bad, _ = self._run_cli(
            "--vault", str(self.vault), "agents", "sync", "--targets", "unknown_agent"
        )
        self.assertEqual(code_bad_target, 1)
        self.assertIn("Unknown agent target", out_bad)

        code_conflict, _, err_conflict = self._run_cli(
            "--vault", str(self.vault), "agents", "sync", "--check", "--force"
        )
        self.assertEqual(code_conflict, 2)
        self.assertIn("--check is read-only", err_conflict)


if __name__ == "__main__":
    unittest.main()
