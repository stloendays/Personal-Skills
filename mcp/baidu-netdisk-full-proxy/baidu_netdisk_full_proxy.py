"""Local stdio bridge to Baidu Netdisk's full MCP SSE service.

The official service exposes the full file-management/search/share tool set
over SSE. Local-file upload remains a separate stdio server because the SSE
service cannot read files on this computer.

The access token is read only at process start from
BAIDU_NETDISK_ACCESS_TOKEN. It is never logged, included in error messages,
or written to a configuration file by this bridge.
"""

from __future__ import annotations

import os
import sys
import logging
from urllib.parse import urlencode

from mcp import ClientSession
from mcp.client.sse import sse_client
from mcp.server import Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server
from mcp.types import (
    EmbeddedResource,
    ImageContent,
    ServerCapabilities,
    TextContent,
    Tool,
    ToolsCapability,
)


TOKEN_ENV = "BAIDU_NETDISK_ACCESS_TOKEN"
SSE_ENDPOINT = "https://mcp-pan.baidu.com/sse"

Content = TextContent | ImageContent | EmbeddedResource


def _write_stderr(message: str) -> None:
    """Write a safe diagnostic without including credentials or URLs."""

    sys.stderr.write(message + "\n")
    sys.stderr.flush()


def _sse_url() -> str:
    """Build the official SSE URL without exposing the token to diagnostics."""

    token = os.environ.get(TOKEN_ENV)
    if not token:
        raise RuntimeError(f"{TOKEN_ENV} is not configured")
    return f"{SSE_ENDPOINT}?{urlencode({'access_token': token})}"


async def main() -> None:
    """Connect to the full remote server and proxy it over local stdio."""

    # The SSE client logs connection errors and endpoint URLs by default. The
    # URL carries the access token, so silence library logging for this bridge.
    logging.disable(logging.CRITICAL)

    try:
        url = _sse_url()
    except RuntimeError as exc:
        _write_stderr(str(exc))
        raise

    server = Server("baidu-netdisk-full", version="0.1.0")

    # Keep one remote MCP session alive for the lifetime of the local client.
    # This avoids putting the token in either Codex or Claude configuration.
    async with sse_client(url, timeout=15, sse_read_timeout=900) as streams:
        async with ClientSession(*streams) as remote_session:
            await remote_session.initialize()
            remote_tools = await remote_session.list_tools()
            tools_by_name = {tool.name: tool for tool in remote_tools.tools}

            @server.list_tools()
            async def list_tools() -> list[Tool]:
                return remote_tools.tools

            @server.call_tool()
            async def call_tool(name: str, arguments: dict) -> list[Content]:
                if name not in tools_by_name:
                    raise ValueError(f"Unknown Baidu Netdisk tool: {name}")

                result = await remote_session.call_tool(name, arguments)
                if result.isError:
                    text_parts = [
                        item.text
                        for item in result.content
                        if isinstance(item, TextContent)
                    ]
                    raise RuntimeError("; ".join(text_parts) or "Remote tool call failed")
                return result.content

            async with stdio_server() as (read_stream, write_stream):
                await server.run(
                    read_stream,
                    write_stream,
                    InitializationOptions(
                        server_name="baidu-netdisk-full",
                        server_version="0.1.0",
                        capabilities=ServerCapabilities(
                            tools=ToolsCapability(listChanged=False)
                        ),
                    ),
                )


if __name__ == "__main__":
    import anyio

    try:
        anyio.run(main)
    except Exception:
        # Do not print exception details: an HTTP client exception can contain
        # the credential-bearing URL. The MCP client will see startup failure.
        _write_stderr("Baidu Netdisk full MCP bridge failed to start")
        raise SystemExit(1)
