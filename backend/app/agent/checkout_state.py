from datetime import datetime, timezone

from sqlalchemy import select

from app.database import SessionLocal

from app.models.order_confirmation import (
    OrderConfirmation
)

from app.agent.pending_confirmation import (
    pending_confirmations
)

from app.schemas.chat import (
    CheckoutPreview,
    CheckoutState
)


def get_checkout_state(
    user_id: str,
    conversation_id: str
) -> CheckoutState | None:

    pending = pending_confirmations.get(
        user_id=user_id,
        conversation_id=conversation_id
    )

    if pending is None:

        return None

    now = datetime.now(timezone.utc)

    with SessionLocal() as db:

        confirmation = db.scalar(
            select(OrderConfirmation)
            .where(
                OrderConfirmation.id
                == pending.confirmation_id,

                OrderConfirmation.user_id
                == user_id,

                OrderConfirmation.used.is_(False)
            )
        )

        if confirmation is None:

            pending_confirmations.clear(
                user_id=user_id,
                conversation_id=conversation_id
            )

            return None

        expires_at = confirmation.expires_at

        if expires_at.tzinfo is None:

            expires_at = expires_at.replace(
                tzinfo=timezone.utc
            )

        if expires_at <= now:

            pending_confirmations.clear(
                user_id=user_id,
                conversation_id=conversation_id
            )

            return None

    preview = pending.preview

    safe_items = []

    for item in preview.get("items", []):

        safe_items.append({
            "dish_id": item["dish_id"],

            "name": (
                item.get("name")
                or item.get("dish_name")
                or "Dish"
            ),

            "quantity": item["quantity"],
            "unit_price": item["unit_price"],
            "subtotal": item["subtotal"]
        })

    safe_preview = CheckoutPreview(

        restaurant_id=preview["restaurant_id"],

        restaurant_name=preview["restaurant_name"],

        items=safe_items,

        total_quantity=preview["total_quantity"],

        subtotal=preview["subtotal"],

        delivery_fee=preview["delivery_fee"],

        taxes=preview["taxes"],

        total_amount=preview["total_amount"],

        budget=preview["budget"],

        remaining_budget=preview["remaining_budget"],

        delivery_address=preview["delivery_address"],

        city=preview["city"],

        distance_km=preview["distance_km"],

        estimated_delivery_minutes=preview[
            "estimated_delivery_minutes"
        ],

        requires_extra_confirmation=(
            pending.requires_extra_confirmation
        ),

        expires_at=expires_at.isoformat()
    )

    stage = "AWAITING_CONFIRMATION"

    if (
        pending.requires_extra_confirmation
        and pending.first_confirmation_received
    ):

        stage = "AWAITING_EXTRA_CONFIRMATION"

    return CheckoutState(
        stage=stage,
        preview=safe_preview
    )