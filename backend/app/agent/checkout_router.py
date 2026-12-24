from app.agent.checkout import create_order_preview

from app.agent.confirmation import (
    ConfirmationIntent,
    detect_confirmation_intent,
    normalize_message
)

from app.agent.order_confirmation import (
    handle_order_confirmation
)

from app.agent.pending_confirmation import (
    pending_confirmations
)


CHECKOUT_PHRASES = {
    "checkout",
    "check out",
    "proceed to checkout",
    "checkout my cart",
    "show order preview",
    "preview my order",
    "preview order",
    "place my order",
    "place the order",
    "order my food",
    "order now",
    "order kar do",
    "order kardo",
    "mera order karo"
}


async def route_checkout(
    mcp,
    user_id: str,
    conversation_id: str,
    message: str
) -> dict | None:

    normalized = normalize_message(message)

    pending = pending_confirmations.get(
        user_id,
        conversation_id
    )

    intent = detect_confirmation_intent(message)

    # Process explicit approval or rejection only
    # when an active preview exists.

    if (
        pending is not None
        and intent != ConfirmationIntent.UNKNOWN
    ):

        return await handle_order_confirmation(
            mcp=mcp,
            user_id=user_id,
            conversation_id=conversation_id,
            message=message
        )

    # Checkout requests generate a preview.
    # They never place an order directly.

    if normalized in CHECKOUT_PHRASES:

        result = await create_order_preview(
            mcp=mcp,
            user_id=user_id,
            conversation_id=conversation_id
        )

        return {
            "handled": True,
            "success": result["success"],
            "reply": result["reply"],
            "order": None,
            "tool_calls": [
                {
                    "tool": "preview_order",
                    "arguments": {},
                    "success": result["success"]
                }
            ]
        }

    # Other messages invalidate the pending approval.
    # A fresh preview is required before placement.

    if pending is not None:

        pending_confirmations.clear(
            user_id,
            conversation_id
        )

    # Approval without an active preview cannot
    # authorize order placement.

    if intent == ConfirmationIntent.APPROVE:

        return {
            "handled": True,
            "success": False,
            "reply": (
                "There is no active order preview. "
                "Please request checkout first."
            ),
            "order": None,
            "tool_calls": []
        }

    # Continue normal Gemini conversation.

    return None