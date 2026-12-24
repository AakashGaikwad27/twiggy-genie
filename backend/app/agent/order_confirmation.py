from app.agent.confirmation import (
    ConfirmationIntent,
    detect_confirmation_intent
)

from app.agent.pending_confirmation import (
    pending_confirmations
)


def format_order_success(order: dict) -> str:

    return "\n".join([
        "## Order Placed Successfully!",
        "",
        f"Order ID: {order['order_id']}",
        f"Restaurant: {order['restaurant_name']}",
        f"Status: {order['status']}",
        f"Total amount: ₹{order['total_amount']}",
        "",
        f"Delivery address: {order['delivery_address']}",
        (
            "Estimated delivery: "
            f"{order['estimated_delivery_minutes']} minutes"
        ),
        "",
        "Your order has been confirmed.",
        "You can now ask me to track your order."
    ])


async def handle_order_confirmation(
    mcp,
    user_id: str,
    conversation_id: str,
    message: str
) -> dict:

    intent = detect_confirmation_intent(message)

    pending = pending_confirmations.get(
        user_id,
        conversation_id
    )

    if intent == ConfirmationIntent.UNKNOWN:

        return {
            "handled": False,
            "success": False,
            "reply": None,
            "order": None,
            "tool_calls": []
        }

    if pending is None:

        return {
            "handled": True,
            "success": False,
            "reply": (
                "There is no active order preview to confirm. "
                "Please request checkout first."
            ),
            "order": None,
            "tool_calls": []
        }

    if intent == ConfirmationIntent.REJECT:

        pending_confirmations.clear(
            user_id,
            conversation_id
        )

        return {
            "handled": True,
            "success": True,
            "reply": (
                "Checkout cancelled. "
                "Your order has not been placed. "
                "Your cart items are still available."
            ),
            "order": None,
            "tool_calls": []
        }

    if (
        pending.requires_extra_confirmation
        and not pending.first_confirmation_received
    ):

        recorded = (
            pending_confirmations.mark_first_confirmation(
                user_id=user_id,
                conversation_id=conversation_id,
                confirmation_id=pending.confirmation_id
            )
        )

        if not recorded:

            return {
                "handled": True,
                "success": False,
                "reply": (
                    "The confirmation is no longer valid. "
                    "Please request a new order preview."
                ),
                "order": None,
                "tool_calls": []
            }

        total = pending.preview["total_amount"]

        return {
            "handled": True,
            "success": True,
            "reply": (
                f"Your order total is ₹{total}, "
                "which exceeds ₹2,000.\n\n"
                "For your safety, a second confirmation "
                "is required.\n\n"
                "Reply **Yes** again to place the order "
                "or **No** to reject it.\n\n"
                "Your order has not been placed yet."
            ),
            "order": None,
            "tool_calls": []
        }

    consumed = pending_confirmations.consume(
        user_id=user_id,
        conversation_id=conversation_id,
        confirmation_id=pending.confirmation_id
    )

    if consumed is None:

        return {
            "handled": True,
            "success": False,
            "reply": (
                "This confirmation is expired or invalid. "
                "Please request a new order preview."
            ),
            "order": None,
            "tool_calls": []
        }

    arguments = {
        "confirmation_id": consumed.confirmation_id,
        "confirmed": True,
        "extra_confirmed": (
            consumed.requires_extra_confirmation
            and consumed.first_confirmation_received
        )
    }

    result = await mcp.call_tool(
        "place_order",
        arguments
    )

    tool_trace = [
        {
            "tool": "place_order",
            "arguments": {
                "confirmed": True,
                "extra_confirmed": arguments[
                    "extra_confirmed"
                ]
            },
            "success": result["success"]
        }
    ]

    if not result["success"]:

        return {
            "handled": True,
            "success": False,
            "reply": (
                "I couldn't complete your order. "
                "Please check your cart and request "
                "a new order preview."
            ),
            "order": None,
            "tool_calls": tool_trace
        }

    order = result["data"]

    return {
        "handled": True,
        "success": True,
        "reply": format_order_success(order),
        "order": order,
        "tool_calls": tool_trace
    }