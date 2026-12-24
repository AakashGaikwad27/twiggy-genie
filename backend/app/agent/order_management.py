from app.agent.confirmation import normalize_message
from app.agent.order_memory import order_memory
from app.agent.pending_confirmation import pending_confirmations


TRACK_PHRASES = {
    "track my order",
    "track order",
    "where is my food",
    "where is my order",
    "order status",
    "show my order status",
    "track my food",
    "mera order kaha hai",
    "mera order kahan hai",
    "order track karo"
}


CANCEL_PHRASES = {
    "cancel my order",
    "cancel order",
    "cancel my food order",
    "cancel the order",
    "order cancel karo",
    "mera order cancel karo"
}


STATUS_LABELS = {
    "PLACED": "Order placed",
    "ACCEPTED": "Restaurant accepted your order",
    "PREPARING": "Food is being prepared",
    "OUT_FOR_DELIVERY": "Your food is out for delivery",
    "DELIVERED": "Order delivered",
    "CANCELLED": "Order cancelled"
}


def format_tracking(order: dict) -> str:

    status = order["status"]

    lines = [
        "## Order Tracking",
        "",
        f"Order ID: {order['order_id']}",
        f"Restaurant: {order['restaurant_name']}",
        "",
        f"**Status: {STATUS_LABELS.get(status, status)}**",
        "",
        f"Total amount: ₹{order['total_amount']}",
        f"Delivery address: {order['delivery_address']}"
    ]

    if status not in {"DELIVERED", "CANCELLED"}:

        lines.append(
            "Original estimated delivery: "
            f"{order['estimated_delivery_minutes']} minutes"
        )

    lines.extend([
        "",
        "**Order Timeline:**"
    ])

    for stage in order.get("timeline", []):

        marker = "✅" if stage["completed"] else "⏳"

        label = STATUS_LABELS.get(
            stage["status"],
            stage["status"]
        )

        lines.append(f"- {marker} {label}")

    if order.get("can_cancel"):

        lines.extend([
            "",
            "You can still cancel this order."
        ])

    else:

        lines.extend([
            "",
            "Cancellation is currently unavailable."
        ])

    return "\n".join(lines)


async def route_order_management(
    mcp,
    user_id: str,
    message: str
) -> dict | None:

    normalized = normalize_message(message)

    if normalized in TRACK_PHRASES:

        operation = "track_order"

    elif normalized in CANCEL_PHRASES:

        operation = "cancel_order"

    else:

        return None

    pending_confirmations.clear_user(user_id)

    order_id = order_memory.get(user_id)

    if not order_id:

        return {
            "reply": (
                "I don't have a recent order saved "
                "for you in this session."
            ),
            "tool_calls": [],
            "order": None
        }

    result = await mcp.call_tool(
        operation,
        {
            "order_id": order_id
        }
    )

    trace = [
        {
            "tool": operation,
            "arguments": {
                "order_id": order_id
            },
            "success": result["success"]
        }
    ]

    if not result["success"]:

        if operation == "cancel_order":

            reply = (
                "I couldn't cancel your order. "
                "It may already be preparing, "
                "delivered or cancelled."
            )

        else:

            reply = (
                "I couldn't retrieve your order status."
            )

        return {
            "reply": reply,
            "tool_calls": trace,
            "order": None
        }

    order = result["data"]

    if operation == "track_order":

        reply = format_tracking(order)

    else:

        reply = "\n".join([
            "## Order Cancelled Successfully",
            "",
            f"Order ID: {order['order_id']}",
            f"Status: {order['status']}",
            f"Order amount: ₹{order['total_amount']}",
            "",
            "Your simulated order has been cancelled."
        ])

    return {
        "reply": reply,
        "tool_calls": trace,
        "order": order
    }