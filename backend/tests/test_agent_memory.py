from google.genai import types

from app.agent.memory import ConversationMemory


def main():

    print("=" * 60)
    print("GENIE CONVERSATION MEMORY TEST")
    print("=" * 60)

    memory = ConversationMemory()

    user_id = "test-user-1"
    conversation_id = "conversation-1"

    assert memory.get_history(
        user_id,
        conversation_id
    ) == []

    print("[PASS] New conversation is empty")

    turn = [
        types.Content(
            role="user",
            parts=[
                types.Part(
                    text="Find Jain food under 300 rupees."
                )
            ]
        ),
        types.Content(
            role="model",
            parts=[
                types.Part(
                    text="Here are three suitable restaurants."
                )
            ]
        )
    ]

    memory.save_turn(
        user_id,
        conversation_id,
        turn
    )

    history = memory.get_history(
        user_id,
        conversation_id
    )

    assert len(history) == 2

    assert history[0].parts[0].text == (
        "Find Jain food under 300 rupees."
    )

    print("[PASS] Conversation history saved")

    assert memory.get_history(
        "test-user-2",
        conversation_id
    ) == []

    print("[PASS] User isolation")

    assert memory.get_history(
        user_id,
        "conversation-2"
    ) == []

    print("[PASS] Conversation isolation")

    for i in range(15):

        memory.save_turn(
            user_id,
            conversation_id,
            turn
        )

    history = memory.get_history(
        user_id,
        conversation_id
    )

    assert len(history) == 20

    print("[PASS] History limit enforced")

    memory.clear(
        user_id,
        conversation_id
    )

    assert memory.get_history(
        user_id,
        conversation_id
    ) == []

    print("[PASS] Conversation reset")

    print("\n" + "=" * 60)
    print("CONVERSATION MEMORY TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":

    main()