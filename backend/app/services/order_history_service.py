from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.restaurant import Restaurant

from app.services.order_simulator import (
    calculate_order_status,
    get_order_timeline,
    get_elapsed_seconds,
    can_cancel_order,
    normalize_datetime
)


def list_user_orders(
    db: Session,
    user: User,
    limit: int = 20,
    offset: int = 0
) -> dict:

    total = db.scalar(
        select(func.count(Order.id))
        .where(Order.user_id == user.id)
    ) or 0

    orders = db.scalars(
        select(Order)
        .where(Order.user_id == user.id)
        .order_by(
            Order.created_at.desc(),
            Order.id.desc()
        )
        .offset(offset)
        .limit(limit)
    ).all()

    if not orders:

        return {
            "total": total,
            "count": 0,
            "limit": limit,
            "offset": offset,
            "has_more": False,
            "orders": []
        }

    order_ids = [
        order.id
        for order in orders
    ]

    restaurant_ids = {
        order.restaurant_id
        for order in orders
    }

    restaurants = db.scalars(
        select(Restaurant)
        .where(
            Restaurant.id.in_(restaurant_ids)
        )
    ).all()

    restaurant_map = {
        restaurant.id: restaurant.name
        for restaurant in restaurants
    }

    order_items = db.scalars(
        select(OrderItem)
        .where(
            OrderItem.order_id.in_(order_ids)
        )
    ).all()

    items_by_order = {}

    for item in order_items:

        items_by_order.setdefault(
            item.order_id,
            []
        ).append({
            "dish_id": item.dish_id,
            "dish_name": item.dish_name,
            "name": item.dish_name,
            "quantity": item.quantity,
            "unit_price": item.unit_price,
            "subtotal": item.subtotal
        })

    results = []

    for order in orders:

        current_status = calculate_order_status(
            order
        )

        results.append({
            "order_id": order.id,

            "status": current_status,

            "restaurant_id": order.restaurant_id,

            "restaurant_name": restaurant_map.get(
                order.restaurant_id,
                "Restaurant unavailable"
            ),

            "items": items_by_order.get(
                order.id,
                []
            ),

            "subtotal": order.subtotal,

            "delivery_fee": order.delivery_fee,

            "taxes": order.taxes,

            "total_amount": order.total_amount,

            "delivery_address": order.delivery_address,

            "city": order.city,

            "estimated_delivery_minutes": (
                order.estimated_delivery_minutes
            ),

            "elapsed_seconds": get_elapsed_seconds(
                order
            ),

            "can_cancel": can_cancel_order(
                order
            ),

            "timeline": get_order_timeline(
                order
            ),

            "created_at": normalize_datetime(
                order.created_at
            ).isoformat(),

            "updated_at": normalize_datetime(
                order.updated_at
            ).isoformat(),

            "cancelled_at": (
                normalize_datetime(
                    order.cancelled_at
                ).isoformat()
                if order.cancelled_at
                else None
            )
        })

    return {
        "total": total,
        "count": len(results),
        "limit": limit,
        "offset": offset,
        "has_more": (
            offset + len(results) < total
        ),
        "orders": results
    }