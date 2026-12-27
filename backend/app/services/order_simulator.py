from datetime import datetime, timezone

from app.models.order import Order
from app.models.order_status import OrderStatus


STATUS_TIMELINE = [
    (0, OrderStatus.PLACED.value),
    (30, OrderStatus.ACCEPTED.value),
    (60, OrderStatus.PREPARING.value),
    (120, OrderStatus.OUT_FOR_DELIVERY.value),
    (180, OrderStatus.DELIVERED.value)
]


def normalize_datetime(value: datetime) -> datetime:

    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def get_elapsed_seconds(order: Order) -> int:

    created_at = normalize_datetime(order.created_at)

    elapsed = (
        datetime.now(timezone.utc) - created_at
    ).total_seconds()

    return max(0, int(elapsed))


def calculate_order_status(order: Order) -> str:

    if order.status in (
        OrderStatus.CANCELLED.value,
        OrderStatus.DELIVERED.value
    ):
        return order.status

    elapsed = get_elapsed_seconds(order)

    current_status = OrderStatus.PLACED.value

    for seconds, status in STATUS_TIMELINE:

        if elapsed >= seconds:
            current_status = status

    return current_status


def get_order_timeline(order: Order) -> list:

    timeline = []

    # Handle cancelled orders separately.
    if order.status == OrderStatus.CANCELLED.value:

        if order.cancelled_at is not None:
            cancelled_at = normalize_datetime(order.cancelled_at)
            created_at = normalize_datetime(order.created_at)

            elapsed = max(
                0,
                int((cancelled_at - created_at).total_seconds())
            )
        else:
            # If cancellation time is unavailable,
            # do not assume that later stages were completed.
            elapsed = 0

        # Include only stages reached before cancellation.
        for seconds, status in STATUS_TIMELINE:

            if elapsed >= seconds:
                timeline.append({
                    "status": status,
                    "after_seconds": seconds,
                    "completed": True
                })

        # Add cancellation as the final completed event.
        timeline.append({
            "status": OrderStatus.CANCELLED.value,
            "completed": True
        })

        return timeline

    # Normal timeline for active or delivered orders.
    elapsed = get_elapsed_seconds(order)

    for seconds, status in STATUS_TIMELINE:

        timeline.append({
            "status": status,
            "after_seconds": seconds,
            "completed": elapsed >= seconds
        })

    return timeline


def can_cancel_order(order: Order) -> bool:

    current_status = calculate_order_status(order)

    return current_status in (
        OrderStatus.PLACED.value,
        OrderStatus.ACCEPTED.value
    )