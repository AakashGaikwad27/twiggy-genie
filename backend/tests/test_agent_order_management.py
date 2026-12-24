import asyncio

from uuid import uuid4

import httpx2

from app.agent.engine import run_genie
from app.agent.mcp_client import connect_genie_mcp
from app.agent.order_memory import order_memory
from app.security.jwt import decode_access_token


BASE_URL = "http://127.0.0.1:8000"


async def create_user():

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

        return response.json()["token"]


async def main():

    print("=" * 60)
    print("GENIE ORDER MANAGEMENT TEST")
    print("=" * 60)

    token = await create_user()

    user_id = decode_access_token(token)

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

    # Test 1: Tracking without an order

    result = await chat("Track my order")

    assert result["order"] is None
    assert result["tool_call_count"] == 0

    print("[PASS] Missing order handled")

    # Test 2: Prepare cart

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

    # Test 3: Generate preview

    result = await chat("Checkout")

    assert result["tool_calls"][0]["success"]

    print("[PASS] Checkout generated")

    # Test 4: Confirm order

    result = await chat("Yes")

    assert result["order"] is not None

    order_id = result["order"]["order_id"]

    print("[PASS] Order placed")

    # Test 5: Verify order memory

    assert order_memory.get(user_id) == order_id

    print("[PASS] Latest order remembered")

    # Test 6: Track order

    result = await chat("Track my order")

    assert result["order"] is not None

    assert result["order"]["order_id"] == order_id

    assert result["tool_calls"][0]["success"]

    print("[PASS] Order tracking successful")

    # Test 7: Cancel order

    result = await chat("Cancel my order")

    assert result["order"] is not None

    assert result["order"]["status"] == "CANCELLED"

    print("[PASS] Order cancelled successfully")

    # Test 8: Track cancelled order

    result = await chat("Where is my food?")

    assert result["order"]["status"] == "CANCELLED"

    print("[PASS] Cancelled status verified")

    # Test 9: Duplicate cancellation

    result = await chat("Cancel my order")

    assert not result["tool_calls"][0]["success"]

    print("[PASS] Duplicate cancellation rejected")

    # Test 10: User isolation

    another_token = await create_user()

    another_user_id = decode_access_token(
        another_token
    )

    assert order_memory.get(another_user_id) is None

    async with connect_genie_mcp(another_token) as mcp:

        result = await mcp.call_tool(
            "track_order",
            {
                "order_id": order_id
            }
        )

        assert not result["success"]

        result = await mcp.call_tool(
            "cancel_order",
            {
                "order_id": order_id
            }
        )

        assert not result["success"]

    print("[PASS] Cross-user order access rejected")

    print("\n" + "=" * 60)
    print("GENIE ORDER MANAGEMENT TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":

    asyncio.run(main())