import os
import json
import time

from contextlib import asynccontextmanager

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


MCP_URL = os.getenv(
    "MCP_URL",
    "http://127.0.0.1:5000/mcp"
)

ALLOWED_TOOLS = {
    "search_restaurants",
    "get_menu",
    "add_to_cart",
    "view_cart",
    "preview_order",
    "place_order",
    "track_order",
    "cancel_order"
}


class MCPToolError(RuntimeError):
    pass


class GenieMCPClient:

    def __init__(self, session):

        self.session = session

    async def list_tools(self):

        response = await self.session.list_tools()

        return [
            tool.model_dump(mode="json")
            for tool in response.tools
            if tool.name in ALLOWED_TOOLS
        ]

    async def call_tool(
        self,
        name: str,
        arguments: dict | None = None
    ):

        if name not in ALLOWED_TOOLS:
            raise MCPToolError("Tool not permitted")

        start = time.perf_counter()

        result = await self.session.call_tool(
            name,
            arguments=arguments or {}
        )

        latency = round(
            (time.perf_counter() - start) * 1000,
            2
        )

        if result.isError:

            raise MCPToolError(
                "MCP tool execution failed: "
                + str(result.content)
            )

        data = result.structuredContent

        if data is None:

            for content in result.content:

                if content.type == "text":

                    try:
                        data = json.loads(content.text)
                        break

                    except json.JSONDecodeError:
                        continue

        if data is None:
            raise MCPToolError("Invalid tool response")

        # Normalize wrapped structured responses.
        if (
            isinstance(data, dict)
            and set(data) == {"result"}
            and isinstance(data["result"], dict)
        ):
            data = data["result"]

        return {
            "tool": name,
            "data": data,
            "latency_ms": latency,
            "success": True
        }


@asynccontextmanager
async def connect_mcp(token: str):

    headers = {
        "Authorization": f"Bearer {token}"
    }

    async with streamablehttp_client(
        MCP_URL,
        headers=headers
    ) as (read, write, _):

        async with ClientSession(read, write) as session:

            await session.initialize()

            yield GenieMCPClient(session)
