import asyncio
import json
import time

from uuid import uuid4

import httpx2

from app.agent.engine import run_genie

from app.agent.memory import conversation_memory

from app.security.jwt import decode_access_token


BASE_URL = "http://127.0.0.1:8000"


async def main():

    print("=" * 60)
    print("GENIE MULTI-TURN CONVERSATION TEST")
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

    user_id = decode_access_token(token)

    conversation_id = str(uuid4())

    messages = [
        (
            "Find three restaurants offering "
            "Jain food under 300 rupees."
        ),
        (
            "Show me the menu of the second restaurant "
            "you recommended."
        ),
        (
            "Which is the cheapest suitable dish "
            "from that restaurant?"
        )
    ]

    results = []

    for index, message in enumerate(
        messages,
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

        results.append(result)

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

        print(
            "Response time:",
            round(elapsed, 2),
            "seconds"
        )

        assert result["reply"]

        assert (
            result["conversation_id"]
            == conversation_id
        )

    assert any(
        call["tool"] == "search_restaurants"
        and call["success"]
        for call in results[0]["tool_calls"]
    )

    print("\n[PASS] Restaurant search successful")

    assert any(
        call["tool"] == "get_menu"
        and call["success"]
        for call in results[1]["tool_calls"]
    )

    print("[PASS] Follow-up menu retrieval successful")

    history = conversation_memory.get_history(
        user_id,
        conversation_id
    )

    assert len(history) >= 6

    print("[PASS] Conversation history retained")

    assert conversation_memory.get_history(
        user_id,
        str(uuid4())
    ) == []

    print("[PASS] New conversation isolation")

    assert conversation_memory.get_history(
        "different-user",
        conversation_id
    ) == []

    print("[PASS] User memory isolation")

    print("\nStored history messages:", len(history))

    print("\n" + "=" * 60)
    print("MULTI-TURN CONVERSATION TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":

    asyncio.run(main())