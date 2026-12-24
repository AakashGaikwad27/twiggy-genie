import asyncio

import httpx2

from app.agent.mcp_client import connect_genie_mcp


BASE_URL = "http://127.0.0.1:8000"
DISH_ID = "D0836"


async def main():

    print("=" * 60)
    print("GENIE CART OPERATIONS TEST")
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

    print("[PASS] Evaluation user created")

    async with connect_genie_mcp(token) as mcp:

        # Test 1: Empty cart
        result = await mcp.call_tool("view_cart")

        assert result["success"]
        assert result["data"]["total_quantity"] == 0

        print("[PASS] Initial cart is empty")

        # Test 2: Add one item
        result = await mcp.call_tool(
            "add_to_cart",
            {
                "dish_id": DISH_ID,
                "quantity": 1
            }
        )

        assert result["success"], result
        assert result["data"]["total_quantity"] == 1

        print("[PASS] Item added successfully")
        print("Cart total:", result["data"]["total_amount"])

        # Test 3: Increase quantity
        result = await mcp.call_tool(
            "add_to_cart",
            {
                "operation": "set_quantity",
                "dish_id": DISH_ID,
                "quantity": 3
            }
        )

        assert result["success"], result
        assert result["data"]["total_quantity"] == 3

        print("[PASS] Quantity increased to 3")
        print("Cart total:", result["data"]["total_amount"])

        # Test 4: Reject excessive budget
        result = await mcp.call_tool(
            "add_to_cart",
            {
                "operation": "set_quantity",
                "dish_id": DISH_ID,
                "quantity": 10
            }
        )

        assert not result["success"]

        cart = await mcp.call_tool("view_cart")

        assert cart["success"]
        assert cart["data"]["total_quantity"] == 3

        print("[PASS] Over-budget modification rejected")
        print("[PASS] Cart unchanged after rejection")

        # Test 5: Reduce quantity
        result = await mcp.call_tool(
            "add_to_cart",
            {
                "operation": "set_quantity",
                "dish_id": DISH_ID,
                "quantity": 1
            }
        )

        assert result["success"], result
        assert result["data"]["total_quantity"] == 1

        print("[PASS] Quantity reduced to 1")

        # Test 6: Generate order preview
        preview = await mcp.call_tool("preview_order")

        assert preview["success"], preview

        confirmation_id = (
            preview["data"]["confirmation_id"]
        )

        print("[PASS] Order preview generated")

        # Test 7: Modify cart after preview
        result = await mcp.call_tool(
            "add_to_cart",
            {
                "operation": "set_quantity",
                "dish_id": DISH_ID,
                "quantity": 2
            }
        )

        assert result["success"], result
        assert result["data"]["total_quantity"] == 2

        print("[PASS] Cart modified after preview")

        # Test 8: Reject outdated confirmation
        result = await mcp.call_tool(
            "place_order",
            {
                "confirmation_id": confirmation_id,
                "confirmed": True
            }
        )

        assert not result["success"]

        print("[PASS] Outdated confirmation rejected")

        # Test 9: Remove item
        result = await mcp.call_tool(
            "add_to_cart",
            {
                "operation": "remove",
                "dish_id": DISH_ID
            }
        )

        assert result["success"], result
        assert result["data"]["total_quantity"] == 0

        print("[PASS] Item removed successfully")

        # Test 10: Add item again
        result = await mcp.call_tool(
            "add_to_cart",
            {
                "dish_id": DISH_ID,
                "quantity": 2
            }
        )

        assert result["success"], result

        print("[PASS] Item added again")

        # Test 11: Clear entire cart
        result = await mcp.call_tool(
            "add_to_cart",
            {
                "operation": "clear"
            }
        )

        assert result["success"], result
        assert result["data"]["total_quantity"] == 0
        assert result["data"]["total_amount"] == 0
        assert result["data"]["restaurant_id"] is None
        assert not result["data"]["can_checkout"]

        print("[PASS] Cart cleared successfully")

        # Test 12: Missing dish ID
        result = await mcp.call_tool(
            "add_to_cart",
            {
                "operation": "add"
            }
        )

        assert not result["success"]

        print("[PASS] Missing dish ID rejected")

        # Test 13: Invalid operation
        result = await mcp.call_tool(
            "add_to_cart",
            {
                "operation": "invalid"
            }
        )

        assert not result["success"]

        print("[PASS] Invalid operation rejected")

    print("\n" + "=" * 60)
    print("CART OPERATIONS TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":

    asyncio.run(main())