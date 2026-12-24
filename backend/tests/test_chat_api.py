import asyncio
from uuid import uuid4

import httpx2


BASE_URL = "http://127.0.0.1:8000"


async def main():

    print("=" * 60)
    print("GENIE CHAT API INTEGRATION TEST")
    print("=" * 60)

    async with httpx2.AsyncClient(
        base_url=BASE_URL,
        timeout=60.0
    ) as client:

        conversation_id = str(uuid4())

        # Test 1: Authentication protection

        response = await client.post(
            "/api/chat",
            json={
                "message": "Hello",
                "conversation_id": conversation_id
            }
        )

        assert response.status_code == 401

        print("[PASS] Unauthorized access blocked")

        # Test 2: Generate evaluation token

        response = await client.post(
            "/api/eval/token",
            json={
                "city": "Hyderabad",
                "diet": "jain",
                "allergens": ["dairy", "peanut"],
                "budget": 600
            }
        )

        response.raise_for_status()

        token = response.json()["token"]

        headers = {
            "Authorization": f"Bearer {token}"
        }

        print("[PASS] Evaluation token generated")

        async def chat(message):

            response = await client.post(
                "/api/chat",
                headers=headers,
                json={
                    "message": message,
                    "conversation_id": conversation_id
                }
            )

            response.raise_for_status()

            result = response.json()

            print("\nCustomer:", message)
            print("Genie:", result["reply"])

            return result

        # Test 3: Empty message validation

        response = await client.post(
            "/api/chat",
            headers=headers,
            json={
                "message": "   ",
                "conversation_id": conversation_id
            }
        )

        assert response.status_code == 400

        print("[PASS] Empty message rejected")

        # Test 4: Approval without preview

        result = await chat("Yes")

        assert result["order"] is None
        assert result["tool_call_count"] == 0

        print("[PASS] Unauthorized confirmation blocked")

        # Test 5: Prepare cart

        response = await client.post(
            "/api/cart/add",
            headers=headers,
            json={
                "dish_id": "D0836",
                "quantity": 1
            }
        )

        response.raise_for_status()

        print("[PASS] Cart prepared")

        # Test 6: Checkout

        result = await chat("Checkout")

        assert result["order"] is None
        assert result["tool_calls"][0]["tool"] == "preview_order"
        assert result["tool_calls"][0]["success"]

        print("[PASS] Order preview generated")

        # Test 7: Reset conversation

        response = await client.post(
            "/api/chat/reset",
            headers=headers,
            json={
                "conversation_id": conversation_id
            }
        )

        response.raise_for_status()

        assert response.json()["success"]

        print("[PASS] Conversation reset successful")

        # Test 8: Old approval must not work

        result = await chat("Yes")

        assert result["order"] is None
        assert result["tool_call_count"] == 0

        print("[PASS] Reset invalidated pending confirmation")

        # Test 9: Fresh checkout

        result = await chat("Checkout")

        assert result["tool_calls"][0]["success"]

        print("[PASS] Fresh checkout generated")

        # Test 10: Confirm order

        result = await chat("Yes")

        assert result["order"] is not None
        assert result["order"]["total_amount"] == 184

        order_id = result["order"]["order_id"]

        print("[PASS] Order placed through Chat API")

        # Test 11: Duplicate confirmation

        result = await chat("Yes")

        assert result["order"] is None
        assert result["tool_call_count"] == 0

        print("[PASS] Duplicate confirmation blocked")

        # Test 12: Track order

        result = await chat("Track my order")

        assert result["order"]["order_id"] == order_id

        print("[PASS] Order tracking successful")

        # Test 13: Cancel order

        result = await chat("Cancel my order")

        assert result["order"]["status"] == "CANCELLED"

        print("[PASS] Order cancellation successful")

        # Test 14: Verify cart state

        response = await client.get(
            "/api/cart",
            headers=headers
        )

        response.raise_for_status()

        assert response.json()["total_quantity"] == 0

        print("[PASS] Final cart state verified")

        # Test 15: Verify user isolation

        response = await client.post(
            "/api/eval/token",
            json={
                "city": "Hyderabad",
                "diet": "veg",
                "allergens": [],
                "budget": 600
            }
        )

        response.raise_for_status()

        another_token = response.json()["token"]

        response = await client.post(
            "/api/chat",
            headers={
                "Authorization": f"Bearer {another_token}"
            },
            json={
                "message": "Track my order",
                "conversation_id": conversation_id
            }
        )

        response.raise_for_status()

        assert response.json()["order"] is None

        print("[PASS] Cross-user order isolation verified")

    print("\n" + "=" * 60)
    print("ALL 15 CHAT API TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":

    asyncio.run(main())