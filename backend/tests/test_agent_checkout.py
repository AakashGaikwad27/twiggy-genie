import asyncio

from uuid import uuid4

import httpx2

from app.agent.engine import run_genie
from app.agent.mcp_client import connect_genie_mcp


BASE_URL = "http://127.0.0.1:8000"


async def main():

    print("=" * 60)
    print("GENIE AGENT CHECKOUT TEST")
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

    async def chat(message):

        result = await run_genie(
            message=message,
            token=token,
            conversation_id=conversation_id
        )

        print("\nCustomer:", message)
        print("\nGenie:", result["reply"])

        return result

    # Test 1: Approval without preview

    result = await chat("Yes")

    assert result["order"] is None
    assert result["tool_call_count"] == 0

    print("[PASS] Approval without preview blocked")

    # Test 2: Prepare cart through MCP

    async with connect_genie_mcp(token) as mcp:

        result = await mcp.call_tool(
            "add_to_cart",
            {
                "dish_id": "D0836",
                "quantity": 1
            }
        )

        assert result["success"]

    print("[PASS] Cart prepared")

    # Test 3: Checkout generates preview only

    result = await chat("Checkout")

    assert result["order"] is None

    assert result["tool_calls"][0]["tool"] == (
        "preview_order"
    )

    assert result["tool_calls"][0]["success"]

    print("[PASS] Checkout generated preview only")

    # Test 4: Reject checkout

    result = await chat("No")

    assert result["order"] is None

    print("[PASS] Checkout rejected")

    # Test 5: Approval after rejection

    result = await chat("Yes")

    assert result["order"] is None
    assert result["tool_call_count"] == 0

    print("[PASS] Rejected confirmation cannot be reused")

    # Test 6: Request a fresh preview

    result = await chat("Place my order")

    assert result["order"] is None

    assert result["tool_calls"][0]["tool"] == (
        "preview_order"
    )

    assert result["tool_calls"][0]["success"]

    print("[PASS] Placement request requires preview")

    # Test 7: Explicit approval

    result = await chat("Yes")

    assert result["order"] is not None

    assert result["order"]["total_amount"] == 184

    assert result["tool_calls"][0]["tool"] == (
        "place_order"
    )

    assert result["tool_calls"][0]["success"]

    order_id = result["order"]["order_id"]

    print("[PASS] Order placed after explicit approval")

    # Test 8: Duplicate approval

    result = await chat("Yes")

    assert result["order"] is None
    assert result["tool_call_count"] == 0

    print("[PASS] Duplicate approval blocked")

    # Test 9: Verify final backend state

    async with connect_genie_mcp(token) as mcp:

        cart = await mcp.call_tool("view_cart")

        assert cart["success"]

        assert cart["data"]["total_quantity"] == 0

        print("[PASS] Cart cleared after order")

        order = await mcp.call_tool(
            "track_order",
            {
                "order_id": order_id
            }
        )

        assert order["success"]

        print("[PASS] Order exists in backend")

    print("\n" + "=" * 60)
    print("GENIE AGENT CHECKOUT TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":

    asyncio.run(main())