import json

from contextlib import asynccontextmanager
import os

import httpx2
import os
from google.genai import types
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


MCP_URL = os.getenv(
    "MCP_SERVER_URL",
    "http://127.0.0.1:8000/mcp"
)


EXPECTED_TOOLS = {
    "search_restaurants",
    "get_menu",
    "add_to_cart",
    "view_cart",
    "preview_order",
    "place_order",
    "track_order",
    "cancel_order"
}


class GenieMCPClient:

    def __init__(self, session):

        self.session = session

    async def list_tools(self):

        result = await self.session.list_tools()

        return result.tools

    async def get_gemini_tools(self):

        mcp_tools = await self.list_tools()

        declarations = []

        for tool in mcp_tools:

            if tool.name not in EXPECTED_TOOLS:

                continue

            declaration = types.FunctionDeclaration(
                name=tool.name,
                description=tool.description or "",
                parameters_json_schema=tool.input_schema
            )

            declarations.append(declaration)

        return [
            types.Tool(
                function_declarations=declarations
            )
        ]

    async def call_tool(
        self,
        name: str,
        arguments: dict | None = None
    ) -> dict:

        if name not in EXPECTED_TOOLS:

            return {
                "success": False,
                "error": "Unknown or unauthorized tool."
            }

        result = await self.session.call_tool(
            name,
            arguments=arguments or {}
        )

        if result.is_error:

            return {
                "success": False,
                "error": "Commerce operation rejected."
            }

        if result.structured_content is not None:

            data = result.structured_content

        else:

            text_content = next(
                (
                    item.text
                    for item in result.content
                    if item.type == "text"
                ),
                None
            )

            if text_content is None:

                return {
                    "success": False,
                    "error": "Empty tool response."
                }

            try:

                data = json.loads(text_content)

            except json.JSONDecodeError:

                return {
                    "success": False,
                    "error": "Invalid tool response."
                }

        return {
            "success": True,
            "data": data
        }


@asynccontextmanager
async def connect_genie_mcp(
    token: str,
    mcp_url: str = MCP_URL
):

    if not token.strip():

        raise ValueError(
            "Authentication token is required."
        )

    async with httpx2.AsyncClient(
        headers={
            "Authorization": f"Bearer {token}"
        },
        timeout=30.0
    ) as http_client:

        async with streamable_http_client(
            mcp_url,
            http_client=http_client,
            terminate_on_close=False
        ) as streams:

            read_stream, write_stream = streams

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                yield GenieMCPClient(session)