import asyncio

from uuid import uuid4

import httpx2

from app.agent.checkout import create_order_preview
from app.agent.mcp_client import connect_genie_mcp
from app.agent.pending_confirmation import (
    pending_confirmations
)
from app.security.jwt import decode_access_token


BASE_URL = "http://127.0.0.1:8000"


async def main():

    print("=" * 60)
    print("SAFE CHECKOUT PREVIEW TEST")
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

    user_id = decode_access_token(token)

    conversation_id = str(uuid4())

    print("[PASS] Evaluation user created")

    async with connect_genie_mcp(token) as mcp:

        # Test 1: Empty cart checkout rejected

        result = await create_order_preview(
            mcp=mcp,
            user_id=user_id,
            conversation_id=conversation_id
        )

        assert not result["success"]

        assert pending_confirmations.get(
            user_id,
            conversation_id
        ) is None

        print("[PASS] Empty cart checkout rejected")

        # Test 2: Add suitable dish

        result = await mcp.call_tool(
            "add_to_cart",
            {
                "dish_id": "D0836",
                "quantity": 2
            }
        )

        assert result["success"], result

        assert result["data"]["total_amount"] == 368

        print("[PASS] Two suitable dishes added")

        # Test 3: Generate preview

        result = await create_order_preview(
            mcp=mcp,
            user_id=user_id,
            conversation_id=conversation_id
        )

        assert result["success"], result

        preview = result["preview"]

        print("\nGENIE ORDER PREVIEW:\n")

        print(result["reply"])

        print()

        assert preview["total_amount"] == 368

        assert preview["total_quantity"] == 2

        assert preview["remaining_budget"] == 232

        assert preview["status"] == (
            "AWAITING_CONFIRMATION"
        )

        assert not preview[
            "requires_extra_confirmation"
        ]

        print("[PASS] Order preview generated")
        print("[PASS] Correct total amount")
        print("[PASS] Correct item quantity")
        print("[PASS] Remaining budget verified")

        # Test 4: Pending confirmation exists

        pending = pending_confirmations.get(
            user_id,
            conversation_id
        )

        assert pending is not None

        assert pending.confirmation_id == (
            preview["confirmation_id"]
        )

        print("[PASS] Pending confirmation stored")

        # Test 5: Verify user isolation

        assert pending_confirmations.get(
            "another-user",
            conversation_id
        ) is None

        print("[PASS] User isolation verified")

        # Test 6: Verify conversation isolation

        assert pending_confirmations.get(
            user_id,
            "another-conversation"
        ) is None

        print("[PASS] Conversation isolation verified")

        # Test 7: Cart must remain unchanged

        cart = await mcp.call_tool("view_cart")

        assert cart["success"]

        assert cart["data"]["total_quantity"] == 2

        assert cart["data"]["total_amount"] == 368

        print("[PASS] Cart remains unchanged")

        # Test 8: Placement without approval rejected

        result = await mcp.call_tool(
            "place_order",
            {
                "confirmation_id": (
                    preview["confirmation_id"]
                ),
                "confirmed": False
            }
        )

        assert not result["success"]

        print("[PASS] Unconfirmed order rejected")

        # Test 9: Generate a new preview

        new_result = await create_order_preview(
            mcp=mcp,
            user_id=user_id,
            conversation_id=conversation_id
        )

        assert new_result["success"]

        new_preview = new_result["preview"]

        assert new_preview["confirmation_id"] != (
            preview["confirmation_id"]
        )

        print("[PASS] New confirmation generated")

        # Test 10: Old confirmation must be invalid

        result = await mcp.call_tool(
            "place_order",
            {
                "confirmation_id": (
                    preview["confirmation_id"]
                ),
                "confirmed": True
            }
        )

        assert not result["success"]

        print("[PASS] Old confirmation rejected")

        pending_confirmations.clear_user(user_id)

    print("\n" + "=" * 60)

    print("SAFE CHECKOUT PREVIEW TEST PASSED")

    print("=" * 60)


if __name__ == "__main__":

    asyncio.run(main())