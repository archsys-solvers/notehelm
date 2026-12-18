"""Unit tests for NoteHelm v0.1 core CLI, vault, doctor, and progress modules."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from notehelm.cli import main
from notehelm.doctor import run_doctor
from notehelm.progress import scan_projects, sync_start_here_progress
from notehelm.vault import build_project_context, capture_to_inbox, search_vault


class NoteHelmCoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name) / "TestVault"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _run_cli(self, *args: str) -> tuple[int, str]:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(list(args))
        return code, buf.getvalue()

    def test_init_creates_healthy_vault_and_preserves_existing_files(self) -> None:
        code, out = self._run_cli("init", str(self.vault), "--project", "Cluster Alpha", "--objective", "Test cluster")
        self.assertEqual(code, 0)
        self.assertIn("Initialized NoteHelm vault", out)
        self.assertTrue((self.vault / "AGENTS.md").is_file())
        self.assertTrue((self.vault / "CLAUDE.md").is_file())
        self.assertTrue((self.vault / "GEMINI.md").is_file())
        self.assertTrue((self.vault / "10 Projects" / "Cluster Alpha.md").is_file())

        report = run_doctor(self.vault)
        self.assertTrue(report.ok, report.to_dict())
        self.assertEqual(report.broken_links, [])
        self.assertEqual(report.secret_findings, [])

        # Re-running init must not overwrite existing notes
        custom = self.vault / "Start Here.md"
        custom.write_text("# Custom Start Here\n", encoding="utf-8")
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        self.assertEqual(custom.read_text(encoding="utf-8"), "# Custom Start Here\n")

    def test_capture_never_overwrites_and_search_finds_source(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        p1 = capture_to_inbox(self.vault, "Check MTU 9000 on VLAN 60", title="VLAN Check", source="Lab run", source_date="17 Dec 2026")
        p2 = capture_to_inbox(self.vault, "Second note same title", title="VLAN Check", source="Lab run")
        self.assertNotEqual(p1, p2)
        self.assertTrue(p1.is_file() and p2.is_file())

        hits = search_vault(self.vault, "MTU 9000")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].rel_path, "00 Inbox/VLAN Check.md")
        self.assertEqual(hits[0].source_date, "17 Dec 2026")

    def test_doctor_detects_broken_links_and_redacts_secrets(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        bad_note = self.vault / "00 Inbox" / "Bad.md"
        fake_tok = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4"
        bad_note.write_text(f"Broken [[Missing Note]] and leaked {fake_tok}\n", encoding="utf-8")

        report = run_doctor(self.vault)
        self.assertFalse(report.ok)
        self.assertEqual(len(report.broken_links), 1)
        self.assertEqual(report.broken_links[0].target, "Missing Note")
        self.assertEqual(len(report.secret_findings), 1)
        self.assertNotIn(fake_tok, report.secret_findings[0].redacted)

    def test_context_bundles_project_and_linked_decision(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        dec = self.vault / "30 Decisions" / "Use Slurm.md"
        dec.write_text("# Decision: Use Slurm\n\n**Status:** confirmed\n", encoding="utf-8")
        hub = self.vault / "10 Projects" / "Cluster Alpha.md"
        hub.write_text(hub.read_text(encoding="utf-8") + "\n- [[Use Slurm]]\n", encoding="utf-8")

        ctx = build_project_context(self.vault, "cluster")
        self.assertIsNotNone(ctx)
        assert ctx is not None
        self.assertEqual(ctx["project"], "Cluster Alpha")
        linked = ctx["linked_notes"]
        self.assertEqual(len(linked), 1)
        self.assertEqual(linked[0]["path"], "30 Decisions/Use Slurm.md")

    def test_progress_scans_checkboxes_and_syncs_start_here(self) -> None:
        self._run_cli("init", str(self.vault), "--project", "Cluster Alpha")
        hub = self.vault / "10 Projects" / "Cluster Alpha.md"
        hub.write_text(hub.read_text(encoding="utf-8").replace("- [ ] Define initial goals", "- [x] Define initial goals"), encoding="utf-8")
        projects = scan_projects(self.vault)
        self.assertEqual(len(projects), 1)
        self.assertEqual(projects[0].done, 1)
        self.assertEqual(projects[0].total, 3)

        self.assertTrue(sync_start_here_progress(self.vault))
        code, raw = self._run_cli("--vault", str(self.vault), "progress", "--write", "--json")
        self.assertEqual(code, 0)
        parsed = json.loads(raw)
        self.assertEqual(parsed[0]["done"], 1)


if __name__ == "__main__":
    unittest.main()
