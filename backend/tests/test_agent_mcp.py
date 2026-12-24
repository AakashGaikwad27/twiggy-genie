import asyncio

import httpx2

from app.agent.mcp_client import (
    connect_genie_mcp,
    EXPECTED_TOOLS
)


BASE_URL = "http://127.0.0.1:8000"


async def main():

    print("=" * 60)
    print("GENIE AGENT MCP CLIENT TEST")
    print("=" * 60)

    async with httpx2.AsyncClient() as client:

        response = await client.post(
            f"{BASE_URL}/api/eval/token",
            json={
                "city": "Hyderabad",
                "diet": "jain",
                "allergens": ["dairy", "peanut"],
                "budget": 300
            }
        )

        response.raise_for_status()

        token = response.json()["token"]

    print("[PASS] Evaluation token generated")

    async with connect_genie_mcp(token) as mcp:

        print("[PASS] Genie MCP client connected")

        tools = await mcp.list_tools()

        actual_tools = {
            tool.name
            for tool in tools
        }

        assert actual_tools == EXPECTED_TOOLS

        print("[PASS] All eight MCP tools discovered")

        gemini_tools = await mcp.get_gemini_tools()

        declarations = (
            gemini_tools[0].function_declarations
        )

        assert len(declarations) == 8

        print("\nGemini function declarations:")

        for declaration in declarations:

            print(" -", declaration.name)

        print(
            "\n[PASS] MCP schemas converted "
            "into Gemini function declarations"
        )

        result = await mcp.call_tool(
            "search_restaurants",
            {
                "max_price": 300,
                "limit": 3
            }
        )

        assert result["success"]

        data = result["data"]

        assert data["count"] > 0

        print("\nRestaurants found:", data["count"])

        for restaurant in data["restaurants"]:

            print(
                restaurant["name"],
                "| Minimum price:",
                restaurant["minimum_price"]
            )

        print("[PASS] Authenticated tool execution")

        invalid = await mcp.call_tool(
            "delete_database"
        )

        assert not invalid["success"]

        print("[PASS] Unauthorized tool rejected")

    print("\n" + "=" * 60)
    print("GENIE MCP CLIENT TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":

    asyncio.run(main())