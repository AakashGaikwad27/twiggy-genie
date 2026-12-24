from app.agent.pending_confirmation import (
    pending_confirmations
)


def format_order_preview(preview: dict) -> str:

    lines = [
        "## Order Preview",
        "",
        f"Restaurant: {preview['restaurant_name']}",
        "",
        "**Items:**"
    ]

    for item in preview["items"]:

        dish_name = (
            item.get("dish_name")
            or item.get("name")
        )

        if not dish_name:

            raise ValueError(
                "Order preview item is missing its name."
            )

        lines.append(
            f"- {dish_name} "
            f"x {item['quantity']} "
            f"— ₹{item['subtotal']}"
        )

    lines.extend([
        "",
        f"Subtotal: ₹{preview['subtotal']}",
        f"Delivery fee: ₹{preview['delivery_fee']}",
        f"Taxes: ₹{preview['taxes']}",
        "",
        f"**Total amount: ₹{preview['total_amount']}**",
        f"Budget: ₹{preview['budget']}",
        f"Remaining budget: ₹{preview['remaining_budget']}",
        "",
        f"Delivery address: {preview['delivery_address']}",
        f"City: {preview['city']}",
        (
            "Estimated delivery: "
            f"{preview['estimated_delivery_minutes']} minutes"
        )
    ])

    if preview.get("requires_extra_confirmation"):

        lines.extend([
            "",
            "**High-value order warning:**",
            "This order exceeds ₹2,000 and requires "
            "two separate confirmations."
        ])

    lines.extend([
        "",
        "Your order has NOT been placed.",
        "",
        "Reply **Yes** to confirm this order "
        "or **No** to reject it."
    ])

    return "\n".join(lines)


async def create_order_preview(
    mcp,
    user_id: str,
    conversation_id: str
) -> dict:

    pending_confirmations.clear_user(user_id)

    result = await mcp.call_tool(
        "preview_order"
    )

    if not result["success"]:

        return {
            "success": False,
            "reply": (
                "I couldn't generate your order preview. "
                "Please check your cart, delivery address "
                "and dietary preferences."
            ),
            "preview": None
        }

    preview = result["data"]

    try:

        reply = format_order_preview(preview)

        pending_confirmations.save(
            user_id=user_id,
            conversation_id=conversation_id,
            preview=preview
        )

    except (KeyError, ValueError, TypeError) as exc:

        print(
            f"[GENIE] Invalid order preview: {exc}"
        )

        print(
            "[GENIE] Preview fields:",
            list(preview.keys())
        )

        print(
            "[GENIE] Item fields:",
            [
                list(item.keys())
                for item in preview.get("items", [])
                if isinstance(item, dict)
            ]
        )

        pending_confirmations.clear_user(user_id)

        return {
            "success": False,
            "reply": (
                "I couldn't display a valid order preview. "
                "Your order has not been placed."
            ),
            "preview": None
        }

    return {
        "success": True,
        "reply": reply,
        "preview": preview
    }