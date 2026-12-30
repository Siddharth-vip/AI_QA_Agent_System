from __future__ import annotations

import json
import sys
from contextlib import asynccontextmanager
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from ..config import settings


@asynccontextmanager
async def open_mcp_session():
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(settings.mcp_server_script)],
        cwd=str(settings.resolved_project_root),
    )
    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            yield session


async def list_mcp_tools() -> list[dict[str, str]]:
    async with open_mcp_session() as session:
        result = await session.list_tools()
        return [
            {
                "name": tool.name,
                "description": tool.description or "",
            }
            for tool in result.tools
        ]


async def call_mcp_tool(tool_name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
    async with open_mcp_session() as session:
        result = await session.call_tool(tool_name, arguments or {})
        if getattr(result, "is_error", False):
            error_parts = [getattr(item, "text", str(item)) for item in result.content]
            raise RuntimeError(f"MCP tool '{tool_name}' failed: {' '.join(error_parts)}")

        text_chunks = [getattr(item, "text", "") for item in result.content if getattr(item, "text", None)]
        raw_text = "\n".join(text_chunks).strip()
        if not raw_text:
            return {}
        try:
            parsed = json.loads(raw_text)
            return parsed if isinstance(parsed, dict) else {"result": parsed}
        except json.JSONDecodeError:
            return {"raw_text": raw_text}
