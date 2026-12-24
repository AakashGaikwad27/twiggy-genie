from datetime import datetime, timedelta, timezone

from app.agent.pending_confirmation import (
    PendingConfirmationStore
)


def create_preview(
    confirmation_id="confirmation-001",
    high_value=False,
    expiry_seconds=300
):

    return {
        "confirmation_id": confirmation_id,

        "total_amount": (
            2500 if high_value else 184
        ),

        "requires_extra_confirmation": high_value,

        "expires_at": (
            datetime.now(timezone.utc)
            + timedelta(seconds=expiry_seconds)
        ).isoformat()
    }


def main():

    print("=" * 60)
    print("PENDING CONFIRMATION SAFETY TEST")
    print("=" * 60)

    store = PendingConfirmationStore()

    user_id = "user-001"
    conversation_id = "conversation-001"

    # Test 1: No pending confirmation

    assert store.get(
        user_id,
        conversation_id
    ) is None

    print("[PASS] Initial confirmation store empty")

    # Test 2: Save order preview

    store.save(
        user_id,
        conversation_id,
        create_preview()
    )

    pending = store.get(
        user_id,
        conversation_id
    )

    assert pending is not None

    assert pending.confirmation_id == "confirmation-001"

    print("[PASS] Order preview stored")

    # Test 3: User isolation

    assert store.get(
        "another-user",
        conversation_id
    ) is None

    print("[PASS] User isolation enforced")

    # Test 4: Conversation isolation

    assert store.get(
        user_id,
        "another-conversation"
    ) is None

    print("[PASS] Conversation isolation enforced")

    # Test 5: Invalid confirmation ID

    assert store.consume(
        user_id,
        conversation_id,
        "invalid-confirmation"
    ) is None

    print("[PASS] Invalid confirmation rejected")

    # Test 6: Consume valid confirmation

    consumed = store.consume(
        user_id,
        conversation_id,
        "confirmation-001"
    )

    assert consumed is not None

    print("[PASS] Valid confirmation consumed")

    # Test 7: Prevent confirmation reuse

    assert store.consume(
        user_id,
        conversation_id,
        "confirmation-001"
    ) is None

    print("[PASS] Confirmation reuse prevented")

    # Test 8: Expired preview rejected

    try:

        store.save(
            user_id,
            conversation_id,
            create_preview(
                expiry_seconds=-10
            )
        )

    except ValueError:

        print("[PASS] Expired preview rejected")

    else:

        raise AssertionError(
            "Expired preview was accepted"
        )

    # Test 9: High-value order

    store.save(
        user_id,
        conversation_id,
        create_preview(
            confirmation_id="high-value-001",
            high_value=True
        )
    )

    assert store.consume(
        user_id,
        conversation_id,
        "high-value-001"
    ) is None

    print("[PASS] High-value order blocked before first approval")

    # Test 10: Record first confirmation

    assert store.mark_first_confirmation(
        user_id,
        conversation_id,
        "high-value-001"
    )

    pending = store.get(
        user_id,
        conversation_id
    )

    assert pending.first_confirmation_received

    print("[PASS] First high-value confirmation recorded")

    # Test 11: Repeated first approval rejected

    assert not store.mark_first_confirmation(
        user_id,
        conversation_id,
        "high-value-001"
    )

    print("[PASS] Repeated first approval rejected")

    # Test 12: Consume after first approval

    assert store.consume(
        user_id,
        conversation_id,
        "high-value-001"
    ) is not None

    print("[PASS] High-value confirmation consumption enabled")

    # Test 13: New preview replaces old preview

    store.save(
        user_id,
        conversation_id,
        create_preview("old-preview")
    )

    store.save(
        user_id,
        "new-conversation",
        create_preview("new-preview")
    )

    assert store.get(
        user_id,
        conversation_id
    ) is None

    print("[PASS] Previous preview invalidated")

    # Test 14: Clear user's confirmations

    store.clear_user(user_id)

    assert store.get(
        user_id,
        "new-conversation"
    ) is None

    print("[PASS] User confirmations cleared")

    print("\n" + "=" * 60)
    print("Passed: 14/14")
    print("PENDING CONFIRMATION TEST PASSED")
    print("=" * 60)


if __name__ == "__main__":

    main()