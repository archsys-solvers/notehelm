"""Unit tests for `notehelm serve` web dashboard and API."""

from __future__ import annotations

import io
import json
import tempfile
import threading
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import ProxyHandler, build_opener

from notehelm.cli import main
from notehelm.web import build_vault_graph, build_vault_snapshot, create_server, read_safe_note


class NoteHelmWebTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name) / "TestVault"
        with redirect_stdout(io.StringIO()):
            main(["init", str(self.vault), "--project", "Cluster Alpha", "--objective", "Build lab"])
        dec = self.vault / "30 Decisions" / "Use Slurm.md"
        dec.write_text(
            "# Decision: Use Slurm\n\n**Status:** confirmed\n**Date:** 18 Dec 2026\n**Project:** [[Cluster Alpha]]\n\n"
            "## Decision\nUse Slurm for job scheduling.\n",
            encoding="utf-8",
        )
        hub = self.vault / "10 Projects" / "Cluster Alpha.md"
        hub.write_text(
            hub.read_text(encoding="utf-8").replace("- [ ] Define initial goals", "- [x] Define initial goals")
            + "\n- [[Use Slurm]]\n",
            encoding="utf-8",
        )
        with redirect_stdout(io.StringIO()):
            main(["--vault", str(self.vault), "capture", "Check MTU 9000", "--title", "VLAN check", "--source", "Lab"])

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_snapshot_includes_projects_decisions_inbox_and_hides_sensitive_files(self) -> None:
        snap = build_vault_snapshot(self.vault)
        self.assertEqual(snap["vault_name"], "TestVault")
        self.assertEqual(snap["summary"]["project_count"], 1)
        self.assertEqual(snap["summary"]["decision_count"], 1)
        self.assertEqual(snap["summary"]["inbox_count"], 1)
        self.assertEqual(snap["summary"]["milestones_done"], 1)
        self.assertEqual(snap["summary"]["milestones_total"], 3)

        self.assertEqual(snap["decisions"][0]["title"], "Use Slurm")
        self.assertEqual(snap["decisions"][0]["status"], "confirmed")
        self.assertEqual(snap["decisions"][0]["project"], "Cluster Alpha")
        self.assertGreater(snap["decisions"][0]["date_ts"], 0)
        self.assertEqual(snap["inbox"][0]["title"], "VLAN check")
        self.assertTrue(all(n["modified"] and n["modified_ts"] > 0 for n in snap["notes"]))
        self.assertEqual(snap["projects"][0]["objective"], "Build lab")
        self.assertEqual(snap["projects"][0]["decision_count"], 1)
        self.assertGreaterEqual(snap["projects"][0]["link_count"], 1)
        self.assertIn("Projects", snap["summary"]["folder_counts"])
        self.assertEqual(snap["summary"]["folder_counts"].get("Agents"), 3)

        # Machine-local files must never appear in notes catalog
        paths = [n["path"] for n in snap["notes"]]
        self.assertNotIn("Access-local.md", paths)

    def test_excerpts_strip_markdown_badges_images_and_html_tags(self) -> None:
        hub = self.vault / "10 Projects" / "Badge Hub.md"
        hub.write_text(
            "# Badge Hub\n\n"
            "[![ci](https://img.shields.io/github/actions/workflow/status/org/repo/ci.yml?branch=main)](https://github.com/org/repo/actions) "
            "[![py](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)\n\n"
            "**Objective:** Clean local CLI (`notehelm`) for [Obsidian](https://obsidian.md) vaults.\n"
            "**Status:** active\n",
            encoding="utf-8",
        )
        note = self.vault / "20 Learning" / "Visual Note.md"
        note.write_text(
            "# Visual Note\n\n"
            "<div align=\"center\"><img src=\"assets/hero.svg\" alt=\"hero\"></div>\n\n"
            "![diagram](assets/diagram.png)\n\n"
            "Plain Markdown summary for [[Badge Hub]] with [docs](https://example.com/docs).\n",
            encoding="utf-8",
        )
        snap = build_vault_snapshot(self.vault)
        by_path = {n["id"]: n for n in snap["graph"]["nodes"]}
        self.assertEqual(
            by_path["10 Projects/Badge Hub.md"]["excerpt"],
            "Clean local CLI (`notehelm`) for Obsidian vaults.",
        )
        self.assertNotIn("shields.io", by_path["10 Projects/Badge Hub.md"]["excerpt"])
        self.assertEqual(
            by_path["20 Learning/Visual Note.md"]["excerpt"],
            "Plain Markdown summary for [[Badge Hub]] with docs.",
        )

    def test_read_safe_note_resolves_backlinks_and_blocks_sensitive_or_escape_paths(self) -> None:
        note = read_safe_note(self.vault, "30 Decisions/Use Slurm.md")
        self.assertIsNotNone(note)
        assert note is not None
        self.assertEqual(note["title"], "Decision: Use Slurm")
        self.assertEqual([b["path"] for b in note["backlinks"]], ["10 Projects/Cluster Alpha.md"])

        for blocked in ("Access-local.md", "../outside.md", "/etc/passwd", ".cursor/rules/second-brain.mdc"):
            self.assertIsNone(read_safe_note(self.vault, blocked), blocked)

    def test_local_http_server_serves_html_api_and_security_headers(self) -> None:
        server = create_server(self.vault, host="127.0.0.1", port=0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        opener = build_opener(ProxyHandler({}))
        try:
            with opener.open(f"http://127.0.0.1:{port}/") as resp:
                self.assertEqual(resp.status, 200)
                self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")
                self.assertIn("default-src 'none'", resp.headers.get("Content-Security-Policy", ""))
                html = resp.read().decode("utf-8")
                self.assertIn('closedby="any"', html)
                self.assertIn("NoteHelm", html)
                for view_id in (
                    "view-overview",
                    "view-graph",
                    "view-doctor",
                    "graph-legend",
                    "ov-map",
                    "graph-canvas",
                    "g-dim-2d",
                    "g-dim-3d",
                    "g-deg-hist",
                ):
                    self.assertIn(f'id="{view_id}"', html)

            with opener.open(f"http://127.0.0.1:{port}/api/vault") as resp:
                data = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(data["projects"][0]["name"], "Cluster Alpha")
                self.assertEqual(data["decisions"][0]["title"], "Use Slurm")

            note_url = f"http://127.0.0.1:{port}/api/note?path={quote('30 Decisions/Use Slurm.md')}"
            with opener.open(note_url) as resp:
                note = json.loads(resp.read().decode("utf-8"))
                self.assertIn("Use Slurm for job scheduling.", note["content"])

            with self.assertRaises(HTTPError) as ctx:
                opener.open(f"http://127.0.0.1:{port}/api/note?path=Access-local.md")
            self.assertEqual(ctx.exception.code, 404)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_graph_captures_valid_and_broken_wikilinks_and_doctor_redacts_secrets(self) -> None:
        bad = self.vault / "00 Inbox" / "Broken.md"
        fake_tok = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4"
        bad.write_text(f"Links to [[Ghost Target]] and {fake_tok}\n", encoding="utf-8")

        graph = build_vault_graph(self.vault)
        node_ids = {n["id"]: n for n in graph["nodes"]}
        self.assertIn("10 Projects/Cluster Alpha.md", node_ids)
        self.assertEqual(node_ids["10 Projects/Cluster Alpha.md"]["done"], 1)
        self.assertEqual(node_ids["10 Projects/Cluster Alpha.md"]["total"], 3)
        self.assertIn("30 Decisions/Use Slurm.md", node_ids)
        self.assertEqual(node_ids["30 Decisions/Use Slurm.md"]["status"], "confirmed")
        self.assertIn("missing:ghost target", node_ids)
        self.assertTrue(node_ids["missing:ghost target"]["missing"])

        edge_pairs = {(e["source"], e["target"], e["broken"]) for e in graph["edges"]}
        self.assertIn(("10 Projects/Cluster Alpha.md", "30 Decisions/Use Slurm.md", False), edge_pairs)
        self.assertIn(("00 Inbox/Broken.md", "missing:ghost target", True), edge_pairs)

        snap = build_vault_snapshot(self.vault)
        self.assertFalse(snap["doctor"]["ok"])
        self.assertEqual(len(snap["doctor"]["broken_links"]), 1)
        self.assertEqual(len(snap["doctor"]["secret_findings"]), 1)
        self.assertNotIn(fake_tok, json.dumps(snap))
        self.assertEqual(snap["agents"]["mode"], "check")

    def test_static_export_and_demo_vault_are_self_contained_and_safe(self) -> None:
        # 1. Built-in demo export via CLI
        demo_out = self.vault.parent / "demo_site"
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["serve", "--demo", "--export", str(demo_out)])
        self.assertEqual(code, 0)
        self.assertIn("Exported static NoteHelm dashboard", buf.getvalue())
        index_html = (demo_out / "index.html").read_text(encoding="utf-8")
        self.assertTrue((demo_out / ".nojekyll").is_file())
        self.assertIn("window.__NOTEHELM_STATIC__", index_html)
        self.assertIn("Home Lab Cluster", index_html)
        self.assertIn("Use plain Markdown over a database", index_html)
        self.assertNotIn("Fresh-session prompt", index_html)

        # 2. Vault export redacts secrets in note bodies and never exports Access-local.md
        fake_tok = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4"
        (self.vault / "00 Inbox" / "Leak.md").write_text(f"token={fake_tok}\n", encoding="utf-8")
        vault_out = self.vault.parent / "vault_site"
        with redirect_stdout(io.StringIO()):
            code2 = main(["--vault", str(self.vault), "serve", "--export", str(vault_out)])
        self.assertEqual(code2, 0)
        exported = (vault_out / "index.html").read_text(encoding="utf-8")
        self.assertNotIn(fake_tok, exported)
        self.assertNotIn("Fresh-session prompt", exported)
        self.assertNotIn('"path": "Access-local.md"', exported)


if __name__ == "__main__":
    unittest.main()
