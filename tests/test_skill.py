"""Unit tests for `notehelm skill install`."""

from __future__ import annotations

import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from notehelm.cli import main


class NoteHelmSkillInstallTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.vault = self.root / "TestVault"
        self.home = self.root / "Home"
        self.home.mkdir()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _run_cli(self, *args: str) -> tuple[int, str, str]:
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_skill_install_creates_canonical_and_links_targets(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")

        # Dry run writes nothing
        code_dry, raw_dry, _ = self._run_cli(
            "--vault", str(self.vault), "skill", "install", "--home", str(self.home), "--dry-run", "--json"
        )
        self.assertEqual(code_dry, 0)
        self.assertTrue(json.loads(raw_dry)["ok"])
        self.assertFalse((self.home / ".agents").exists())

        # Check fails before install
        code_pre, _, _ = self._run_cli(
            "--vault", str(self.vault), "skill", "install", "--home", str(self.home), "--check"
        )
        self.assertEqual(code_pre, 1)

        # Install creates canonical ~/.agents skill and links ~/.claude and ~/.codex
        code_inst, raw_inst, _ = self._run_cli(
            "--vault",
            str(self.vault),
            "skill",
            "install",
            "--home",
            str(self.home),
            "--remote-repo",
            "example/second-brain",
            "--json",
        )
        self.assertEqual(code_inst, 0, raw_inst)
        data = json.loads(raw_inst)
        self.assertTrue(data["ok"])
        self.assertEqual(data["remote_repo"], "example/second-brain")

        agents_skill = self.home / ".agents" / "skills" / "second-brain" / "SKILL.md"
        claude_skill = self.home / ".claude" / "skills" / "second-brain" / "SKILL.md"
        codex_skill = self.home / ".codex" / "skills" / "second-brain" / "SKILL.md"
        self.assertTrue(agents_skill.is_file())
        self.assertTrue(claude_skill.is_file())
        self.assertTrue(codex_skill.is_file())

        content = agents_skill.read_text(encoding="utf-8")
        self.assertIn(str(self.vault.resolve()), content)
        self.assertIn("example/second-brain", content)

        # Check now passes across all 3 targets
        code_check, out_check, _ = self._run_cli(
            "--vault",
            str(self.vault),
            "skill",
            "install",
            "--home",
            str(self.home),
            "--remote-repo",
            "example/second-brain",
            "--check",
        )
        self.assertEqual(code_check, 0, out_check)
        self.assertIn("RESULT: IN SYNC", out_check)

    def test_skill_install_copy_mode_and_symlink_fallback(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")

        # Simulate Windows without symlink permissions -> automatic fallback to copy
        with mock.patch("notehelm.skill.os.symlink", side_effect=OSError("symlinks disabled")):
            code, raw, _ = self._run_cli(
                "--vault", str(self.vault), "skill", "install", "--home", str(self.home), "--json"
            )
        self.assertEqual(code, 0, raw)
        items = {item["target"]: item for item in json.loads(raw)["items"]}
        self.assertEqual(items["agents"]["action"], "created")
        self.assertEqual(items["claude"]["action"], "copied")
        self.assertEqual(items["codex"]["action"], "copied")
        self.assertFalse((self.home / ".claude" / "skills" / "second-brain").is_symlink())

        # Check passes for copied targets too
        code_check, _, _ = self._run_cli(
            "--vault", str(self.vault), "skill", "install", "--home", str(self.home), "--check"
        )
        self.assertEqual(code_check, 0)

    def test_skill_install_preserves_custom_skill_unless_force(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        custom_dir = self.home / ".agents" / "skills" / "second-brain"
        custom_dir.mkdir(parents=True)
        custom_file = custom_dir / "SKILL.md"
        custom_file.write_text("# My custom local skill\n", encoding="utf-8")

        # Default install skips customized SKILL.md
        code_skip, raw_skip, _ = self._run_cli(
            "--vault",
            str(self.vault),
            "skill",
            "install",
            "--home",
            str(self.home),
            "--targets",
            "agents",
            "--json",
        )
        self.assertEqual(code_skip, 0)
        self.assertEqual(json.loads(raw_skip)["items"][0]["action"], "skipped")
        self.assertIn("My custom local skill", custom_file.read_text(encoding="utf-8"))

        # --force updates it cleanly
        code_force, raw_force, _ = self._run_cli(
            "--vault",
            str(self.vault),
            "skill",
            "install",
            "--home",
            str(self.home),
            "--targets",
            "agents",
            "--force",
            "--json",
        )
        self.assertEqual(code_force, 0)
        self.assertEqual(json.loads(raw_force)["items"][0]["action"], "updated")
        self.assertIn(str(self.vault.resolve()), custom_file.read_text(encoding="utf-8"))

    def test_skill_install_autodetects_origin_and_refuses_inside_vault(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        subprocess.run(["git", "-C", str(self.vault), "init"], capture_output=True, check=True)
        subprocess.run(
            ["git", "-C", str(self.vault), "remote", "add", "origin", "git@github.com:alice/my-notes.git"],
            capture_output=True,
            check=True,
        )

        # Must refuse installing inside vault directory (never leak local paths into Git)
        code_bad, out_bad, _ = self._run_cli(
            "--vault", str(self.vault), "skill", "install", "--home", str(self.vault)
        )
        self.assertEqual(code_bad, 1)
        self.assertIn("inside the vault directory", out_bad)

        # Auto-detects GitHub remote slug from origin
        code_ok, raw_ok, _ = self._run_cli(
            "--vault", str(self.vault), "skill", "install", "--home", str(self.home), "--copy", "--json"
        )
        self.assertEqual(code_ok, 0, raw_ok)
        self.assertEqual(json.loads(raw_ok)["remote_repo"], "alice/my-notes")

        # Check also auto-detects origin and passes without repeating --remote-repo
        code_chk, out_chk, _ = self._run_cli(
            "--vault", str(self.vault), "skill", "install", "--home", str(self.home), "--check"
        )
        self.assertEqual(code_chk, 0, out_chk)

    def test_skill_install_validates_flags_and_names(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        code_name, out_name, _ = self._run_cli(
            "--vault", str(self.vault), "skill", "install", "--home", str(self.home), "--name", "../escape"
        )
        self.assertEqual(code_name, 1)
        self.assertIn("Invalid skill name", out_name)

        code_conflict, _, err_conflict = self._run_cli(
            "--vault", str(self.vault), "skill", "install", "--home", str(self.home), "--check", "--force"
        )
        self.assertEqual(code_conflict, 2)
        self.assertIn("--check is read-only", err_conflict)


if __name__ == "__main__":
    unittest.main()
