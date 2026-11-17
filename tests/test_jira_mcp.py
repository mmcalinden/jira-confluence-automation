import base64
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import urllib.error
from unittest.mock import patch

from mcp import Client, StdioServerParameters
from mcp.types import CallToolResult, TextContent

from tools import jira_mcp


ENV = {
    "JIRA_BASE_URL": "https://example.atlassian.net",
    "JIRA_EMAIL": "test@example.com",
    "JIRA_API_TOKEN": "test-only-token",
}


def text(result: CallToolResult) -> str:
    return "\n".join(block.text for block in result.content if isinstance(block, TextContent))


class JiraMCPTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.database = self.root / "private" / "ledger.sqlite3"
        self.source = self.root / "reviewed items.json"
        self.server = jira_mcp.build_server(self.database)
        environment = patch.dict(os.environ, ENV)
        environment.start()
        self.addCleanup(environment.stop)

    async def call(self, name, arguments=None):
        async with Client(self.server) as client:
            return await client.call_tool(name, arguments or {})

    async def test_tool_discovery_and_confirmation_gate(self):
        async with Client(self.server) as client:
            tools = {tool.name: tool for tool in (await client.list_tools()).tools}
        self.assertEqual(set(tools), {"check_jira_connection", "create_jira_tasks"})
        self.assertTrue(tools["check_jira_connection"].annotations.read_only_hint)
        self.assertFalse(tools["create_jira_tasks"].annotations.read_only_hint)
        self.assertNotIn("database", tools["create_jira_tasks"].input_schema["properties"])
        with patch.object(jira_mcp.subprocess, "run") as run:
            result = await self.call("create_jira_tasks", {"input_path": str(self.source)})
        self.assertTrue(result.is_error)
        self.assertIn("authorization", text(result))
        run.assert_not_called()
        self.assertFalse(self.database.exists())

    async def test_connection_authentication_without_writes(self):
        with patch.object(jira_mcp.urllib.request, "build_opener") as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.status = 200
            response.read.return_value = b'{"accountId":"test-account"}'
            result = await self.call("check_jira_connection")
        self.assertFalse(result.is_error)
        request = opener.return_value.open.call_args.args[0]
        self.assertEqual(request.get_method(), "GET")
        self.assertEqual(request.full_url, ENV["JIRA_BASE_URL"] + "/rest/api/3/myself")
        expected = base64.b64encode(b"test@example.com:test-only-token").decode()
        self.assertEqual(request.get_header("Authorization"), f"Basic {expected}")
        self.assertEqual(opener.return_value.open.call_args.kwargs["timeout"], 30)
        self.assertNotIn(ENV["JIRA_API_TOKEN"], text(result))
        self.assertFalse(self.database.exists())

    async def test_connection_errors_are_explicit_and_do_not_expose_secrets(self):
        for error in (
            urllib.error.HTTPError(ENV["JIRA_BASE_URL"], 401, "unauthorized", {}, None),
            urllib.error.HTTPError(ENV["JIRA_BASE_URL"], 302, "redirect", {}, None),
            urllib.error.URLError(ENV["JIRA_API_TOKEN"]),
            TimeoutError(),
        ):
            with self.subTest(error=type(error).__name__), patch.object(
                jira_mcp.urllib.request, "build_opener"
            ) as opener:
                opener.return_value.open.side_effect = error
                result = await self.call("check_jira_connection")
            self.assertTrue(result.is_error)
            self.assertNotIn(ENV["JIRA_API_TOKEN"], text(result))
        with patch.object(jira_mcp.urllib.request, "build_opener") as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.status = 200
            for body in (b"not-json", b"[]", b"{}"):
                response.read.return_value = body
                self.assertTrue((await self.call("check_jira_connection")).is_error)

    async def test_missing_configuration_and_invalid_input_do_not_launch_creation(self):
        with patch.dict(os.environ, {"JIRA_API_TOKEN": ""}), patch.object(
            jira_mcp.subprocess, "run"
        ) as run:
            result = await self.call("create_jira_tasks", {
                "input_path": str(self.source), "confirm_creation": True,
            })
            self.assertTrue(result.is_error)
            self.assertTrue((await self.call("check_jira_connection")).is_error)
            run.assert_not_called()
        for source in ("relative.json", str(self.source)):
            with patch.object(jira_mcp.subprocess, "run") as run:
                result = await self.call("create_jira_tasks", {
                    "input_path": source, "confirm_creation": True,
                })
                self.assertTrue(result.is_error)
                run.assert_not_called()

    async def test_cli_outcomes_and_partial_failures_are_preserved(self):
        self.source.write_text("[]", encoding="utf-8")
        for code, stdout, stderr in (
            (0, "one: created: TEAM-1 https://example.atlassian.net/browse/TEAM-1", ""),
            (1, "one: created: TEAM-1\nother: pending: outcome unknown", "bad: invalid: reviewed must be true"),
            (0, "", ""),
        ):
            with self.subTest(code=code, stdout=stdout), patch.object(
                jira_mcp.subprocess, "run",
                return_value=subprocess.CompletedProcess([], code, stdout, stderr),
            ) as run:
                result = await self.call("create_jira_tasks", {
                    "input_path": str(self.source), "confirm_creation": True,
                })
            self.assertEqual(result.is_error, code != 0 or not stdout)
            self.assertIn(stdout, text(result))
            self.assertIn(stderr, text(result))
            command = run.call_args.args[0]
            self.assertEqual(command[0], sys.executable)
            self.assertEqual(command[-1], str(self.database))
            self.assertNotIn(ENV["JIRA_API_TOKEN"], command)
            self.assertNotIn("shell", run.call_args.kwargs)

    async def test_stdio_handshake_and_real_cli_skip_and_validation(self):
        reviewed = {
            "id": "test-item",
            "task": "Review migration",
            "project_key": "TEAM",
            "assignee": "Alex",
            "meeting_reference": "Test meeting",
            "priority_id": "3",
            "reviewed": True,
            "duplicate_decision": "skip",
        }
        parameters = StdioServerParameters(
            command=sys.executable,
            args=[str(jira_mcp.ROOT / "tools" / "jira_mcp.py"), "--database", str(self.database)],
            env=ENV,
            cwd=self.root,
        )
        async with Client(parameters, read_timeout_seconds=30) as client:
            self.assertEqual(client.server_info.name, "jira-ticket-creation")
            self.assertEqual(len((await client.list_tools()).tools), 2)
            for review, expected_error in ((True, False), (False, True)):
                reviewed["reviewed"] = review
                self.source.write_text(json.dumps([reviewed]), encoding="utf-8")
                result = await client.call_tool("create_jira_tasks", {
                    "input_path": str(self.source), "confirm_creation": True,
                })
                self.assertEqual(result.is_error, expected_error, text(result))
                self.assertIn("invalid" if expected_error else "skipped", text(result))
        with closing(sqlite3.connect(self.database)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM jira_creation_ledger").fetchone()[0], 0)

    def test_requires_persistent_absolute_database(self):
        for database in (Path(":memory:"), Path("relative.sqlite3")):
            with self.subTest(database=database), self.assertRaises(jira_mcp.jira.InputError):
                jira_mcp.build_server(database)


if __name__ == "__main__":
    unittest.main()
