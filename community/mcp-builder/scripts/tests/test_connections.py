"""Runtime contract checks for the MCP SDK v2 Streamable HTTP client."""

import io
import json
import sys
import unittest
from contextlib import asynccontextmanager, redirect_stderr
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from mcp.types import Annotations, CallToolResult, ListToolsResult, TextContent, Tool

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import connections  # noqa: E402 - import itself checks the installed SDK API
import evaluation  # noqa: E402 - exercise the evaluator's runtime imports too


class PackageImportTests(unittest.TestCase):
    def test_evaluator_uses_connection_factory(self):
        self.assertIs(evaluation.create_connection, connections.create_connection)

    def test_invalid_connection_arguments_do_not_echo_input(self):
        diagnostics = io.StringIO()
        with redirect_stderr(diagnostics):
            headers = evaluation.parse_headers(["example-input", "Accept: application/json"])
            environment = evaluation.parse_env_vars(["example-input", "MODE=validation"])

        self.assertEqual(headers, {"Accept": "application/json"})
        self.assertEqual(environment, {"MODE": "validation"})
        self.assertNotIn("example-input", diagnostics.getvalue())
        self.assertIn("without a colon", diagnostics.getvalue())
        self.assertIn("without an equals sign", diagnostics.getvalue())


class ListToolsTests(unittest.IsolatedAsyncioTestCase):
    async def test_lists_tools_in_the_shape_the_evaluator_sends(self):
        schema = {"type": "object", "properties": {"name": {"type": "string"}}}
        connection = connections.MCPConnectionStdio(command="unused")
        connection.session = SimpleNamespace(list_tools=AsyncMock(return_value=ListToolsResult(
            tools=[Tool(name="read_example", description="Read an example.", input_schema=schema)],
        )))

        self.assertEqual(await connection.list_tools(), [
            {"name": "read_example", "description": "Read an example.", "input_schema": schema},
        ])


class EvaluatorToolResultTests(unittest.IsolatedAsyncioTestCase):
    async def forward_tool_result(self, **mock_behavior):
        connection = connections.MCPConnectionStdio(command="unused")
        connection.session = SimpleNamespace(call_tool=AsyncMock(**mock_behavior))
        tool_use = SimpleNamespace(type="tool_use", name="read_example", input={}, id="example-call")
        create = Mock(side_effect=[
            SimpleNamespace(stop_reason="tool_use", content=[tool_use]),
            SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(text="example")]),
        ])
        client = SimpleNamespace(messages=SimpleNamespace(create=create))

        await evaluation.agent_loop(client, "test-model", "Read the example.", [], connection)

        connection.session.call_tool.assert_awaited_once_with("read_example", arguments={})
        messages = create.call_args_list[1].kwargs["messages"]
        return messages[2]["content"][0]

    async def test_serializes_successful_sdk_content(self):
        response = await self.forward_tool_result(return_value=CallToolResult(
            content=[
                TextContent(type="text", text="synthetic résumé", meta={"trace": "internal"}),
                TextContent(type="text", text="user-only example", annotations=Annotations(audience=["user"])),
            ],
        ))

        self.assertFalse(response["is_error"])
        self.assertEqual(response["tool_use_id"], "example-call")
        self.assertEqual(json.loads(response["content"]), [
            {"type": "text", "text": "synthetic résumé"},
        ])

    async def test_does_not_forward_server_diagnostics(self):
        response = await self.forward_tool_result(return_value=CallToolResult(
            is_error=True,
            content=[TextContent(type="text", text="private diagnostic")],
        ))

        self.assertTrue(response["is_error"])
        self.assertEqual(response["content"], "The MCP tool reported an error.")

    async def test_does_not_forward_exception_details(self):
        response = await self.forward_tool_result(side_effect=RuntimeError("private diagnostic"))

        self.assertTrue(response["is_error"])
        self.assertEqual(response["content"], "The MCP tool could not complete the request.")


class FakeHTTPClient:
    def __init__(self, events):
        self.events = events

    async def __aenter__(self):
        self.events.append("http enter")
        return self

    async def __aexit__(self, *_):
        self.events.append("http exit")


class FakeSession:
    def __init__(self, events, read, write):
        self.events = events
        self.read = read
        self.write = write
        self.initialize = AsyncMock()

    async def __aenter__(self):
        self.events.append("session enter")
        return self

    async def __aexit__(self, *_):
        self.events.append("session exit")


class HTTPConnectionTests(unittest.IsolatedAsyncioTestCase):
    async def test_v2_transport_receives_owned_client_and_closes_in_order(self):
        events = []
        client = FakeHTTPClient(events)
        session = FakeSession(events, "read", "write")
        seen = {}

        @asynccontextmanager
        async def transport(*, url, http_client):
            seen["url"] = url
            seen["http_client"] = http_client
            events.append("transport enter")
            try:
                yield ("read", "write")
            finally:
                events.append("transport exit")

        def make_client(*, headers, timeout):
            seen["headers"] = headers
            seen["timeout"] = timeout
            return client

        def make_session(read, write):
            self.assertEqual((read, write), ("read", "write"))
            return session

        with (
            patch.object(connections.httpx2, "AsyncClient", side_effect=make_client),
            patch.object(connections, "streamable_http_client", side_effect=transport),
            patch.object(connections, "ClientSession", side_effect=make_session),
        ):
            connection = connections.create_connection(
                "http", url="https://example.test/mcp", headers={"X-Test": "value"}
            )
            async with connection as entered:
                self.assertIs(entered.session, session)
                session.initialize.assert_awaited_once_with()

        self.assertEqual(seen["url"], "https://example.test/mcp")
        self.assertIs(seen["http_client"], client)
        self.assertEqual(seen["headers"], {"X-Test": "value"})
        self.assertEqual((seen["timeout"].connect, seen["timeout"].read), (30, 300))
        self.assertEqual(
            events,
            [
                "http enter",
                "transport enter",
                "session enter",
                "session exit",
                "transport exit",
                "http exit",
            ],
        )
        self.assertIsNone(connection.session)

    async def test_initialization_failure_closes_transport_and_http_client(self):
        events = []
        client = FakeHTTPClient(events)
        session = FakeSession(events, "read", "write")
        session.initialize.side_effect = RuntimeError("initialization failed")

        @asynccontextmanager
        async def transport(*, url, http_client):
            self.assertEqual(url, "https://example.test/mcp")
            self.assertIs(http_client, client)
            events.append("transport enter")
            try:
                yield ("read", "write")
            finally:
                events.append("transport exit")

        with (
            patch.object(connections.httpx2, "AsyncClient", return_value=client),
            patch.object(connections, "streamable_http_client", side_effect=transport),
            patch.object(connections, "ClientSession", return_value=session),
        ):
            connection = connections.MCPConnectionHTTP("https://example.test/mcp")
            with self.assertRaisesRegex(RuntimeError, "initialization failed"):
                async with connection:
                    self.fail("initialization should fail before entering the body")

        self.assertEqual(
            events,
            [
                "http enter",
                "transport enter",
                "session enter",
                "session exit",
                "transport exit",
                "http exit",
            ],
        )
