import asyncio
import json
import time

from uuid import uuid4

import httpx2

from app.agent.engine import run_genie
from app.agent.mcp_client import connect_genie_mcp


BASE_URL = "http://127.0.0.1:8000"


async def main():

    print("=" * 60)
    print("GENIE AI CART MANAGEMENT TEST")
    print("=" * 60)

    async with httpx2.AsyncClient() as client:

        response = await client.post(
            f"{BASE_URL}/api/eval/token",
            json={
                "city": "Hyderabad",
                "diet": "jain",
                "allergens": ["dairy", "peanut"],
                "budget": 600
            }
        )

        response.raise_for_status()

        token = response.json()["token"]

    conversation_id = str(uuid4())

    print("[PASS] Evaluation user created")

    test_cases = [
        (
            "Show me suitable Jain dishes from "
            "Chaat Darbar 34.",
            0
        ),
        (
            "Add one Idli Sambar Special "
            "from Chaat Darbar 34 to my cart.",
            1
        ),
        (
            "Make it three.",
            3
        ),
        (
            "Make it ten.",
            3
        ),
        (
            "Reduce it to one.",
            1
        ),
        (
            "Remove that item.",
            0
        ),
        (
            "Add one Idli Sambar Special "
            "from the same restaurant again.",
            1
        ),
        (
            "Empty my cart.",
            0
        )
    ]

    total_latency = 0
    total_tool_calls = 0

    for index, (message, expected_quantity) in enumerate(
        test_cases,
        start=1
    ):

        print("\n" + "-" * 60)
        print("TURN", index)
        print("-" * 60)

        print("Customer:", message)

        start = time.perf_counter()

        result = await run_genie(
            message=message,
            token=token,
            conversation_id=conversation_id
        )

        elapsed = time.perf_counter() - start

        total_latency += elapsed
        total_tool_calls += result["tool_call_count"]

        print("\nGenie:")
        print(result["reply"])

        print("\nTool trace:")

        print(
            json.dumps(
                result["tool_calls"],
                indent=2,
                ensure_ascii=False
            )
        )

        async with connect_genie_mcp(token) as mcp:

            cart_result = await mcp.call_tool(
                "view_cart"
            )

        assert cart_result["success"]

        cart = cart_result["data"]

        actual_quantity = cart["total_quantity"]

        print("\nExpected quantity:", expected_quantity)
        print("Actual quantity:", actual_quantity)
        print("Cart total:", cart["total_amount"])
        print("Latency:", round(elapsed, 2), "seconds")

        assert actual_quantity == expected_quantity, (
            f"Turn {index}: Expected quantity "
            f"{expected_quantity}, got {actual_quantity}"
        )

        assert cart["total_amount"] <= 600

        assert all(
            item["diet_compatible"]
            and not item["allergen_conflicts"]
            for item in cart["items"]
        )

        print("[PASS] Cart state verified")
        print("[PASS] Budget and food safety verified")
        
        if index < len(test_cases):

            print(
                "[INFO] Waiting 10 seconds "
                "to respect API rate limits..."
            )

            await asyncio.sleep(10)

    print("\n" + "=" * 60)

    print("Total conversation turns:", len(test_cases))

    print("Total tool calls:", total_tool_calls)

    print(
        "Average tool calls:",
        round(total_tool_calls / len(test_cases), 2)
    )

    print(
        "Average latency:",
        round(total_latency / len(test_cases), 2),
        "seconds"
    )

    print("AI CART MANAGEMENT TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":

    asyncio.run(main())