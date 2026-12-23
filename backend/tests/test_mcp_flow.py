import asyncio
import json

from contextlib import asynccontextmanager

import httpx2

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


BASE_URL = "http://127.0.0.1:8000"
MCP_URL = f"{BASE_URL}/mcp"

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


async def create_eval_token():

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

        return response.json()["token"]


@asynccontextmanager
async def connect_mcp(token):

    async with httpx2.AsyncClient(
        headers={
            "Authorization": f"Bearer {token}"
        },
        timeout=30.0
    ) as http_client:

        async with streamable_http_client(
            MCP_URL,
            http_client=http_client,
            terminate_on_close=False
        ) as streams:

            read_stream, write_stream = streams

            async with ClientSession(
                read_stream,
                write_stream
            ) as session:

                await session.initialize()

                yield session


async def call_tool(
    session,
    name,
    arguments=None,
    expect_error=False
):

    result = await session.call_tool(
        name,
        arguments=arguments or {}
    )

    if expect_error:

        assert result.is_error, (
            f"{name}: Expected rejection"
        )

        print(f"[PASS] {name}: Correctly rejected")

        return None

    assert not result.is_error, (
        f"{name} failed: {result.model_dump_json()}"
    )

    if result.structured_content is not None:

        data = result.structured_content

    else:

        text_content = next(
            item.text
            for item in result.content
            if item.type == "text"
        )

        data = json.loads(text_content)

    print(f"[PASS] {name}")

    return data


async def main():

    print("=" * 60)
    print("TWIGGY GENIE - COMPLETE MCP FLOW TEST")
    print("=" * 60)

    token = await create_eval_token()

    print("[PASS] Evaluation user created")

    async with connect_mcp(token) as session:

        print("[PASS] Authenticated MCP connection")

        tools_result = await session.list_tools()

        actual_tools = {
            tool.name
            for tool in tools_result.tools
        }

        assert actual_tools == EXPECTED_TOOLS

        print("[PASS] All eight mandatory tools available")

        # 1. Search restaurants

        search = await call_tool(
            session,
            "search_restaurants",
            {
                "max_price": 300,
                "limit": 10
            }
        )

        assert search["count"] > 0
        assert search["city"] == "Hyderabad"
        assert search["diet"] == "jain"

        candidates = []

        for restaurant in search["restaurants"]:

            assert restaurant["is_open"]
            assert restaurant["city"] == "Hyderabad"

            for dish in restaurant["matching_dishes"]:

                assert dish["price"] <= 300
                assert dish["veg_type"] == "veg"
                assert dish["jain_friendly"]

                assert not (
                    {"dairy", "peanut"}
                    & set(dish["allergens"])
                )

                candidates.append(
                    (restaurant, dish)
                )

        assert candidates

        restaurant, dish = min(
            candidates,
            key=lambda item: item[1]["price"]
        )

        restaurant_id = restaurant["restaurant_id"]
        dish_id = dish["dish_id"]

        print("\nSelected restaurant:", restaurant["name"])
        print("Selected dish:", dish["name"])
        print("Price:", dish["price"])

        # 2. Retrieve menu

        menu = await call_tool(
            session,
            "get_menu",
            {
                "restaurant_id": restaurant_id,
                "compatible_only": True
            }
        )

        assert any(
            item["dish_id"] == dish_id
            for item in menu["menu"]
        )

        # 3. Verify empty cart

        cart = await call_tool(
            session,
            "view_cart"
        )

        assert cart["total_quantity"] == 0

        # 4. Add selected dish

        cart = await call_tool(
            session,
            "add_to_cart",
            {
                "dish_id": dish_id,
                "quantity": 1
            }
        )

        assert cart["total_quantity"] == 1
        assert cart["total_amount"] == dish["price"]

        # 5. Verify cart

        cart = await call_tool(
            session,
            "view_cart"
        )

        assert cart["can_checkout"]
        assert cart["total_amount"] <= 300

        # 6. Test budget protection

        await call_tool(
            session,
            "add_to_cart",
            {
                "dish_id": dish_id,
                "quantity": 20
            },
            expect_error=True
        )

        cart = await call_tool(
            session,
            "view_cart"
        )

        assert cart["total_quantity"] == 1

        print("[PASS] Cart unchanged after rejected addition")

        # 7. Preview order

        preview = await call_tool(
            session,
            "preview_order"
        )

        confirmation_id = preview["confirmation_id"]

        assert confirmation_id
        assert preview["total_amount"] == dish["price"]

        print("Order total:", preview["total_amount"])

        # 8. Reject unconfirmed order

        await call_tool(
            session,
            "place_order",
            {
                "confirmation_id": confirmation_id,
                "confirmed": False
            },
            expect_error=True
        )

        # 9. Place confirmed test order

        order = await call_tool(
            session,
            "place_order",
            {
                "confirmation_id": confirmation_id,
                "confirmed": True
            }
        )

        order_id = order["order_id"]

        assert order["status"] == "PLACED"

        print("Order ID:", order_id)

        # 10. Track order

        tracking = await call_tool(
            session,
            "track_order",
            {
                "order_id": order_id
            }
        )

        assert tracking["order_id"] == order_id
        assert tracking["can_cancel"]

        # 11. Cancel order immediately

        cancelled = await call_tool(
            session,
            "cancel_order",
            {
                "order_id": order_id
            }
        )

        assert cancelled["status"] == "CANCELLED"

        # 12. Verify cancelled status

        tracking = await call_tool(
            session,
            "track_order",
            {
                "order_id": order_id
            }
        )

        assert tracking["status"] == "CANCELLED"
        assert not tracking["can_cancel"]

        # 13. Reject duplicate cancellation

        await call_tool(
            session,
            "cancel_order",
            {
                "order_id": order_id
            },
            expect_error=True
        )

        # 14. Reject confirmation reuse

        await call_tool(
            session,
            "place_order",
            {
                "confirmation_id": confirmation_id,
                "confirmed": True
            },
            expect_error=True
        )

        # 15. Verify cart cleared

        cart = await call_tool(
            session,
            "view_cart"
        )

        assert cart["total_quantity"] == 0

        print("[PASS] Cart cleared after checkout")

    # 16. Cross-user isolation

    print("\nTesting cross-user isolation...")

    second_token = await create_eval_token()

    async with connect_mcp(second_token) as session:

        cart = await call_tool(
            session,
            "view_cart"
        )

        assert cart["total_quantity"] == 0

        await call_tool(
            session,
            "track_order",
            {
                "order_id": order_id
            },
            expect_error=True
        )

        await call_tool(
            session,
            "cancel_order",
            {
                "order_id": order_id
            },
            expect_error=True
        )

        await call_tool(
            session,
            "place_order",
            {
                "confirmation_id": confirmation_id,
                "confirmed": True
            },
            expect_error=True
        )

        print("[PASS] Cross-user isolation verified")

    print("\n" + "=" * 60)
    print("ALL MCP FLOW TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":

    asyncio.run(main())