import asyncio
import json
import time

import httpx2

from app.agent.engine import run_genie


BASE_URL = "http://127.0.0.1:8000"


async def main():

    print("=" * 60)
    print("GENIE AI AGENT ENGINE TEST")
    print("=" * 60)

    async with httpx2.AsyncClient() as client:

        response = await client.post(
            f"{BASE_URL}/api/eval/token",
            json={
                "city": "Hyderabad",
                "diet": "jain",
                "allergens": [
                    "dairy",
                    "peanut"
                ],
                "budget": 300
            }
        )

        response.raise_for_status()

        token = response.json()["token"]

    print("[PASS] Evaluation user created")

    message = (
        "Find me Jain food under 300 rupees. "
        "Show me three suitable restaurants."
    )

    print("\nCustomer:", message)

    start = time.perf_counter()

    result = await run_genie(
        message=message,
        token=token
    )

    elapsed = time.perf_counter() - start

    print("\nGenie:")
    print(result["reply"])

    print("\nTool execution trace:")

    print(
        json.dumps(
            result["tool_calls"],
            indent=2,
            ensure_ascii=False
        )
    )

    print(
        "\nTotal tool calls:",
        result["tool_call_count"]
    )

    print(
        "Response time:",
        round(elapsed, 2),
        "seconds"
    )

    assert result["reply"]

    assert any(
        call["tool"] == "search_restaurants"
        and call["success"]
        for call in result["tool_calls"]
    )

    assert all(
        call["tool"] in {
            "search_restaurants",
            "get_menu",
            "view_cart",
            "track_order"
        }
        for call in result["tool_calls"]
    )

    print("\n[PASS] AI response generated")
    print("[PASS] Actual MCP tool executed")
    print("[PASS] Read-only tool restriction enforced")

    print("\n" + "=" * 60)
    print("GENIE AI AGENT ENGINE TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":

    asyncio.run(main())