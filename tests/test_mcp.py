"""Unit tests for the NoteHelm MCP server (`notehelm mcp`)."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from typing import Any

from notehelm.cli import main
from notehelm.mcp import CLIENT_CONFIGS, LATEST_PROTOCOL_VERSION, McpServer


class McpTestBase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.vault = Path(self.tmp.name) / "TestVault"
        with redirect_stdout(io.StringIO()):
            main(["init", str(self.vault), "--project", "Cluster Alpha"])
        decision = self.vault / "30 Decisions" / "Use Slurm.md"
        decision.write_text(
            "# Decision: Use Slurm\n\n**Status:** confirmed\n**Date:** 17 Dec 2026\n**Project:** [[Cluster Alpha]]\n\n"
            "## Decision\nUse Slurm as the scheduler.\n",
            encoding="utf-8",
        )
        hub = self.vault / "10 Projects" / "Cluster Alpha.md"
        hub.write_text(hub.read_text(encoding="utf-8") + "\n- [[Use Slurm]]\n", encoding="utf-8")
        self.log = io.StringIO()
        self.server = self.make_server()
        self._next_id = 0

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def make_server(self, **kwargs: Any) -> McpServer:
        return McpServer(self.vault, log=self.log, **kwargs)

    def request(self, method: str, params: dict[str, Any] | None = None, server: McpServer | None = None) -> dict[str, Any]:
        self._next_id += 1
        msg: dict[str, Any] = {"jsonrpc": "2.0", "id": self._next_id, "method": method}
        if params is not None:
            msg["params"] = params
        reply = (server or self.server).handle(msg)
        assert isinstance(reply, dict)
        self.assertEqual(reply["id"], self._next_id)
        return reply

    def call(self, name: str, arguments: dict[str, Any] | None = None, server: McpServer | None = None) -> dict[str, Any]:
        reply = self.request("tools/call", {"name": name, "arguments": arguments or {}}, server=server)
        self.assertIn("result", reply, reply)
        return reply["result"]


class NoteHelmMcpProtocolTests(McpTestBase):
    def test_initialize_negotiates_version_and_ships_vault_rules(self) -> None:
        reply = self.request(
            "initialize",
            {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "test-client", "version": "1"}},
        )
        result = reply["result"]
        self.assertEqual(result["protocolVersion"], "2025-06-18")
        self.assertEqual(result["serverInfo"]["name"], "notehelm")
        self.assertIn("tools", result["capabilities"])
        self.assertIn("Working rules for AI agents", result["instructions"])
        self.assertIn("test-client", self.log.getvalue())

        unknown = self.request("initialize", {"protocolVersion": "1999-01-01"}, server=self.make_server())
        self.assertEqual(unknown["result"]["protocolVersion"], LATEST_PROTOCOL_VERSION)

    def test_tools_list_has_schemas_and_read_only_annotations(self) -> None:
        tools = {t["name"]: t for t in self.request("tools/list")["result"]["tools"]}
        for name in (
            "vault_status",
            "search_vault",
            "get_project_context",
            "list_projects",
            "find_decision",
            "read_note",
            "check_vault_health",
            "preview_backup",
        ):
            self.assertIn(name, tools)
            self.assertEqual(tools[name]["inputSchema"]["type"], "object")
            self.assertTrue(tools[name]["annotations"]["readOnlyHint"])
        self.assertEqual(tools["search_vault"]["inputSchema"]["required"], ["query"])

    def test_protocol_errors_ping_and_notifications(self) -> None:
        self.assertEqual(self.request("ping")["result"], {})
        self.assertEqual(self.request("resources/list")["error"]["code"], -32601)
        self.assertEqual(self.request("tools/call", {"name": "nope"})["error"]["code"], -32602)
        self.assertIsNone(self.server.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}))
        self.assertTrue(self.server.initialized)
        self.assertIsNone(self.server.handle({"jsonrpc": "2.0", "id": 9, "result": {}}))
        self.assertEqual(self.server.handle({"id": 1, "method": "ping"})["error"]["code"], -32600)
        self.assertEqual(json.loads(self.server.handle_line("{not json"))["error"]["code"], -32700)

    def test_serve_loop_writes_only_json_lines_to_stdout(self) -> None:
        lines = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "vault_status", "arguments": {}}},
        ]
        instream = io.StringIO("\n".join(json.dumps(m) for m in lines) + "\n\n")
        outstream = io.StringIO()
        code = self.server.serve(instream, outstream)
        self.assertEqual(code, 0)
        replies = [json.loads(line) for line in outstream.getvalue().splitlines()]
        self.assertEqual([r["id"] for r in replies], [1, 2])
        self.assertFalse(replies[1]["result"]["isError"])
        self.assertIn("serving", self.log.getvalue())


class NoteHelmMcpReadToolTests(McpTestBase):
    def test_search_returns_cited_hits_and_hides_machine_local_notes(self) -> None:
        result = self.call("search_vault", {"query": "Slurm scheduler"})
        self.assertFalse(result["isError"])
        self.assertIn("`30 Decisions/Use Slurm.md:", result["content"][0]["text"])
        self.assertEqual(result["structuredContent"]["hits"][0]["source_date"], "17 Dec 2026")

        local = self.call("search_vault", {"query": "Fresh-session prompt"})
        paths = [h["rel_path"] for h in local["structuredContent"]["hits"]]
        self.assertNotIn("Access-local.md", paths)

        missing = self.call("search_vault", {"query": "kubernetes"})
        self.assertIn("not found", missing["content"][0]["text"])

        bad = self.call("search_vault", {})
        self.assertTrue(bad["isError"])

    def test_project_context_and_unknown_project(self) -> None:
        ctx = self.call("get_project_context", {"project": "cluster"})
        self.assertFalse(ctx["isError"])
        self.assertIn("30 Decisions/Use Slurm.md", ctx["content"][0]["text"])

        missing = self.call("get_project_context", {"project": "Nope"})
        self.assertTrue(missing["isError"])
        self.assertIn("Cluster Alpha", missing["content"][0]["text"])

    def test_find_decision_keeps_status_and_original_wording(self) -> None:
        result = self.call("find_decision", {"query": "slurm"})
        decision = result["structuredContent"]["decisions"][0]
        self.assertEqual(decision["status"], "confirmed")
        self.assertEqual(decision["date"], "17 Dec 2026")
        self.assertIn("Use Slurm as the scheduler.", result["content"][0]["text"])
        self.assertEqual(self.call("find_decision", {"query": "kafka"})["structuredContent"]["decisions"], [])

    def test_read_note_by_path_and_name_with_guards(self) -> None:
        by_path = self.call("read_note", {"path": "30 Decisions/Use Slurm.md"})
        self.assertIn("Source: `30 Decisions/Use Slurm.md` · source date 17 Dec 2026", by_path["content"][0]["text"])
        by_name = self.call("read_note", {"path": "Use Slurm"})
        self.assertEqual(by_name["structuredContent"]["path"], "30 Decisions/Use Slurm.md")

        for blocked in ("../outside.md", "Access-local.md", "/etc/passwd", ".cursor/rules/x.md"):
            res = self.call("read_note", {"path": blocked})
            self.assertTrue(res["isError"], blocked)

    def test_health_status_projects_and_backup_preview(self) -> None:
        health = self.call("check_vault_health")
        self.assertIn("RESULT: HEALTHY", health["content"][0]["text"])
        status = self.call("vault_status")
        self.assertEqual(status["structuredContent"]["projects"][0]["name"], "Cluster Alpha")
        projects = self.call("list_projects")
        self.assertIn("[[Cluster Alpha]]", projects["content"][0]["text"])
        preview = self.call("preview_backup")
        self.assertIn("never commits or pushes", preview["content"][0]["text"])

    def test_structured_content_only_for_newer_protocols(self) -> None:
        old = self.make_server()
        old.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}})
        result = self.call("list_projects", server=old)
        self.assertNotIn("structuredContent", result)


class NoteHelmMcpWriteToolTests(McpTestBase):
    def test_capture_saves_new_note_with_client_origin(self) -> None:
        self.request("initialize", {"protocolVersion": "2025-06-18", "clientInfo": {"name": "claude-code"}})
        first = self.call("capture_inbox", {"text": "Check MTU 9000 on VLAN 60", "title": "VLAN check"})
        second = self.call("capture_inbox", {"text": "Second note", "title": "VLAN check"})
        self.assertFalse(first["isError"])
        self.assertEqual(first["structuredContent"]["path"], "00 Inbox/VLAN check.md")
        self.assertEqual(second["structuredContent"]["path"], "00 Inbox/VLAN check (2).md")
        saved = (self.vault / "00 Inbox" / "VLAN check.md").read_text(encoding="utf-8")
        self.assertIn("**Origin:** claude-code via NoteHelm MCP", saved)
        self.assertIn("Check MTU 9000 on VLAN 60", saved)

    def test_capture_refuses_secrets_and_writes_nothing(self) -> None:
        fake_token = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4"
        result = self.call("capture_inbox", {"text": f"my token is {fake_token}", "title": "Leak"})
        self.assertTrue(result["isError"])
        self.assertIn("GitHub token", result["content"][0]["text"])
        self.assertNotIn(fake_token, result["content"][0]["text"])
        self.assertFalse((self.vault / "00 Inbox" / "Leak.md").exists())

    def test_update_progress_previews_by_default_then_applies(self) -> None:
        start_here = self.vault / "Start Here.md"
        hub = self.vault / "10 Projects" / "Cluster Alpha.md"
        hub.write_text(
            hub.read_text(encoding="utf-8").replace("- [ ] Define initial goals", "- [x] Define initial goals"),
            encoding="utf-8",
        )
        before = start_here.read_text(encoding="utf-8")

        preview = self.call("update_progress")
        self.assertIn("Preview only", preview["content"][0]["text"])
        self.assertFalse(preview["structuredContent"]["applied"])
        self.assertEqual(start_here.read_text(encoding="utf-8"), before)

        applied = self.call("update_progress", {"apply": True})
        self.assertTrue(applied["structuredContent"]["changed"])
        self.assertIn("`1 / 3`", start_here.read_text(encoding="utf-8"))

    def test_read_only_mode_hides_and_blocks_write_tools(self) -> None:
        server = self.make_server(read_only=True)
        listed = {t["name"] for t in self.request("tools/list", server=server)["result"]["tools"]}
        self.assertNotIn("capture_inbox", listed)
        self.assertNotIn("update_progress", listed)
        self.assertIn("search_vault", listed)

        blocked = self.call("capture_inbox", {"text": "hello"}, server=server)
        self.assertTrue(blocked["isError"])
        self.assertIn("--read-only", blocked["content"][0]["text"])
        self.assertEqual(list((self.vault / "00 Inbox").glob("*.md")), [])

        init = self.request("initialize", {"protocolVersion": "2025-06-18"}, server=server)
        self.assertIn("read-only", init["result"]["instructions"])

    def test_write_tools_are_annotated_honestly(self) -> None:
        tools = {t["name"]: t["annotations"] for t in self.request("tools/list")["result"]["tools"]}
        self.assertFalse(tools["capture_inbox"]["readOnlyHint"])
        self.assertFalse(tools["capture_inbox"]["destructiveHint"])
        self.assertFalse(tools["update_progress"]["readOnlyHint"])
        self.assertTrue(tools["update_progress"]["destructiveHint"])


class NoteHelmMcpConfigTests(McpTestBase):
    def _print_config(self, client: str, *extra: str) -> tuple[str, str]:
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(["--vault", str(self.vault), "mcp", "--print-config", client, *extra])
        self.assertEqual(code, 0)
        return out.getvalue(), err.getvalue()

    def test_json_clients_print_valid_config_with_vault_path(self) -> None:
        vault = str(self.vault.resolve())
        for client in ("cursor", "gemini", "antigravity"):
            out, err = self._print_config(client)
            entry = json.loads(out)["mcpServers"]["notehelm"]
            self.assertEqual(entry["args"][-3:], ["--vault", vault, "mcp"])
            self.assertIn(CLIENT_CONFIGS[client][1], err)
        vscode = json.loads(self._print_config("vscode")[0])["servers"]["notehelm"]
        self.assertEqual(vscode["type"], "stdio")

    def test_claude_codex_and_read_only_flag(self) -> None:
        claude, _ = self._print_config("claude", "--read-only")
        self.assertTrue(claude.startswith("claude mcp add --scope user notehelm -- "))
        self.assertTrue(claude.strip().endswith("mcp --read-only"))

        codex, _ = self._print_config("codex")
        self.assertIn("[mcp_servers.notehelm]", codex)
        if sys.version_info >= (3, 11):
            import tomllib

            parsed = tomllib.loads(codex)["mcp_servers"]["notehelm"]
            self.assertEqual(parsed["args"][-1], "mcp")

        everything, _ = self._print_config("all")
        for label, _where in CLIENT_CONFIGS.values():
            self.assertIn(f"# {label}:", everything)


if __name__ == "__main__":
    unittest.main()
