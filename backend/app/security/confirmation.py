import hashlib
import json
import secrets

from datetime import datetime, timezone


def generate_confirmation_id() -> str:

    return secrets.token_urlsafe(32)


def generate_cart_fingerprint(
    cart: dict,
    profile: dict
) -> str:

    snapshot = {
        "cart_id": cart["cart_id"],
        "restaurant_id": cart["restaurant_id"],
        "total_amount": cart["total_amount"],
        "profile": profile,
        "items": sorted(
            [
                {
                    "dish_id": item["dish_id"],
                    "quantity": item["quantity"],
                    "unit_price": item["unit_price"]
                }
                for item in cart["items"]
            ],
            key=lambda item: item["dish_id"]
        )
    }

    serialized = json.dumps(
        snapshot,
        sort_keys=True,
        separators=(",", ":")
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def is_confirmation_expired(
    expires_at: datetime
) -> bool:

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(
            tzinfo=timezone.utc
        )

    return datetime.now(timezone.utc) >= expires_at