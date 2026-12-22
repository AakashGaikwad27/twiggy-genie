from datetime import datetime, timezone, timedelta

from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.config import settings
from app.models.user import User
from app.models.dish import Dish
from app.models.restaurant import Restaurant
from app.models.order_confirmation import OrderConfirmation

from app.services.cart_service import view_cart
from app.services.delivery import (
    calculate_distance,
    calculate_delivery_eta
)
from app.services.restaurant_service import CITY_COORDINATES

from app.security.confirmation import (
    generate_confirmation_id,
    generate_cart_fingerprint
)
from sqlalchemy import select, delete

from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.cart import Cart
from app.models.cart_item import CartItem
from app.models.order_status import OrderStatus

from app.security.confirmation import (
    is_confirmation_expired
)

from app.services.order_simulator import (
    calculate_order_status,
    get_order_timeline,
    get_elapsed_seconds,
    can_cancel_order,
    normalize_datetime
)

def get_profile_snapshot(user: User):

    return {
        "city": user.city,
        "address": user.address,
        "latitude": user.latitude,
        "longitude": user.longitude,
        "diet": user.diet,
        "allergens": sorted(user.allergens or []),
        "budget": user.budget
    }


def preview_order(db: Session, user: User):

    cart = view_cart(db, user)

    if not cart["items"]:
        raise HTTPException(
            status_code=400,
            detail="Cart is empty"
        )

    if not cart["can_checkout"]:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Cart cannot be checked out",
                "warnings": cart["warnings"]
            }
        )

    if not user.address or not user.address.strip():
        raise HTTPException(
            status_code=400,
            detail="Delivery address is required"
        )

    restaurant = db.get(
        Restaurant,
        cart["restaurant_id"]
    )

    if not restaurant or not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is unavailable"
        )

    latitude = user.latitude
    longitude = user.longitude

    if latitude is None or longitude is None:
        latitude, longitude = CITY_COORDINATES[user.city]

    distance = calculate_distance(
        latitude,
        longitude,
        restaurant.lat,
        restaurant.lng
    )

    prep_times = []

    for item in cart["items"]:

        dish = db.get(Dish, item["dish_id"])

        if not dish:
            raise HTTPException(
                status_code=400,
                detail="A cart item is no longer available"
            )

        prep_times.append(dish.prep_minutes)

    eta = calculate_delivery_eta(
        distance,
        max(prep_times)
    )

    subtotal = cart["total_amount"]

    delivery_fee = 0
    taxes = 0

    total_amount = subtotal + delivery_fee + taxes

    if total_amount > user.budget:
        raise HTTPException(
            status_code=400,
            detail="Order exceeds your budget"
        )

    requires_extra_confirmation = (
        total_amount >
        settings.HIGH_VALUE_ORDER_THRESHOLD
    )

    confirmation_id = generate_confirmation_id()

    expires_at = datetime.now(timezone.utc) + timedelta(
        seconds=settings.CONFIRMATION_EXPIRE_SECONDS
    )

    fingerprint = generate_cart_fingerprint(
        cart,
        get_profile_snapshot(user)
    )

    preview = {
        "restaurant_id": restaurant.id,
        "restaurant_name": restaurant.name,
        "items": cart["items"],
        "total_quantity": cart["total_quantity"],
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "taxes": taxes,
        "total_amount": total_amount,
        "budget": user.budget,
        "remaining_budget": user.budget - total_amount,
        "delivery_address": user.address,
        "city": user.city,
        "distance_km": distance,
        "estimated_delivery_minutes": eta,
        "requires_extra_confirmation": (
            requires_extra_confirmation
        )
    }

    # Invalidate previous confirmations for this user.
    db.execute(
        update(OrderConfirmation)
        .where(
            OrderConfirmation.user_id == user.id,
            OrderConfirmation.used.is_(False)
        )
        .values(used=True)
    )

    confirmation = OrderConfirmation(
        id=confirmation_id,
        user_id=user.id,
        cart_id=cart["cart_id"],
        cart_fingerprint=fingerprint,
        preview_data=preview,
        used=False,
        requires_extra_confirmation=(
            requires_extra_confirmation
        ),
        expires_at=expires_at
    )

    db.add(confirmation)
    db.commit()

    return {
        **preview,
        "confirmation_id": confirmation_id,
        "expires_at": expires_at.isoformat(),
        "status": "AWAITING_CONFIRMATION",
        "message": (
            "Please confirm the order before placing it."
        )
    }
def place_order(
    db: Session,
    user: User,
    confirmation_id: str,
    confirmed: bool = False,
    extra_confirmed: bool = False
):

    if confirmed is not True:
        raise HTTPException(
            status_code=400,
            detail="Explicit user confirmation is required"
        )
    confirmation = db.scalar(
        select(OrderConfirmation).where(
            OrderConfirmation.id == confirmation_id,
            OrderConfirmation.user_id == user.id
        )
    )

    if not confirmation:
        raise HTTPException(
            status_code=404,
            detail="Confirmation not found"
        )

    if confirmation.used:
        raise HTTPException(
            status_code=409,
            detail="Confirmation already used or invalidated"
        )

    if is_confirmation_expired(
        confirmation.expires_at
    ):
        raise HTTPException(
            status_code=400,
            detail="Confirmation expired. Generate a new preview."
        )

    if (
        confirmation.requires_extra_confirmation
        and extra_confirmed is not True
    ):
        raise HTTPException(
            status_code=400,
            detail="Additional high-value order confirmation required"
        )

    cart = view_cart(db, user)

    if not cart["items"]:
        raise HTTPException(
            status_code=400,
            detail="Cart is empty"
        )

    if not cart["can_checkout"]:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Cart validation failed",
                "warnings": cart["warnings"]
            }
        )

    current_fingerprint = generate_cart_fingerprint(
        cart,
        get_profile_snapshot(user)
    )

    if (
        current_fingerprint
        != confirmation.cart_fingerprint
    ):
        raise HTTPException(
            status_code=409,
            detail="Cart or profile changed. Generate a new preview."
        )

    preview = confirmation.preview_data

    if preview["total_amount"] > user.budget:
        raise HTTPException(
            status_code=400,
            detail="Order exceeds budget"
        )

    if (
        preview["total_amount"]
        > settings.HIGH_VALUE_ORDER_THRESHOLD
        and extra_confirmed is not True
    ):
        raise HTTPException(
            status_code=400,
            detail="Additional confirmation required"
        )

    try:

        # Consume the confirmation atomically.
        result = db.execute(
    update(OrderConfirmation)
    .where(
        OrderConfirmation.id == confirmation_id,
        OrderConfirmation.user_id == user.id,
        OrderConfirmation.used.is_(False),
        OrderConfirmation.expires_at >
        datetime.now(timezone.utc)
    )
    .values(used=True)
    .execution_options(synchronize_session=False)
)

        if result.rowcount != 1:
            raise HTTPException(
                status_code=409,
                detail="Confirmation unavailable"
            )

        order = Order(
            user_id=user.id,
            restaurant_id=preview["restaurant_id"],
            confirmation_id=confirmation_id,
            status=OrderStatus.PLACED.value,
            subtotal=preview["subtotal"],
            delivery_fee=preview["delivery_fee"],
            taxes=preview["taxes"],
            total_amount=preview["total_amount"],
            delivery_address=preview["delivery_address"],
            city=preview["city"],
            estimated_delivery_minutes=(
                preview["estimated_delivery_minutes"]
            ),
            profile_snapshot=get_profile_snapshot(user)
        )

        db.add(order)
        db.flush()

        for item in cart["items"]:

            order_item = OrderItem(
                order_id=order.id,
                dish_id=item["dish_id"],
                dish_name=item["name"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                subtotal=item["subtotal"]
            )

            db.add(order_item)

        # Clear the cart within the same transaction.
        db.execute(
            delete(CartItem).where(
                CartItem.cart_id == cart["cart_id"]
            )
        )

        cart_record = db.get(
            Cart,
            cart["cart_id"]
        )

        cart_record.restaurant_id = None

        db.commit()
        db.refresh(order)

        return {
            "order_id": order.id,
            "status": order.status,
            "restaurant_name": preview["restaurant_name"],
            "items": preview["items"],
            "total_amount": order.total_amount,
            "delivery_address": order.delivery_address,
            "estimated_delivery_minutes": (
                order.estimated_delivery_minutes
            ),
            "created_at": order.created_at.isoformat(),
            "message": "Order placed successfully"
        }

    except Exception:
        db.rollback()
        raise
    
def track_order(
    db: Session,
    user: User,
    order_id: str
):

    order = db.scalar(
        select(Order).where(
            Order.id == order_id,
            Order.user_id == user.id
        )
    )

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    current_status = calculate_order_status(order)

    if order.status != current_status:

        order.status = current_status

        db.commit()
        db.refresh(order)

    restaurant = db.get(
        Restaurant,
        order.restaurant_id
    )

    order_items = db.scalars(
        select(OrderItem).where(
            OrderItem.order_id == order.id
        )
    ).all()

    items = [
        {
            "dish_id": item.dish_id,
            "name": item.dish_name,
            "quantity": item.quantity,
            "unit_price": item.unit_price,
            "subtotal": item.subtotal
        }
        for item in order_items
    ]

    return {
        "order_id": order.id,
        "status": order.status,
        "restaurant_id": order.restaurant_id,
        "restaurant_name": (
            restaurant.name if restaurant else None
        ),
        "items": items,
        "total_amount": order.total_amount,
        "delivery_address": order.delivery_address,
        "city": order.city,
        "estimated_delivery_minutes": (
            order.estimated_delivery_minutes
        ),
        "elapsed_seconds": get_elapsed_seconds(order),
        "can_cancel": can_cancel_order(order),
        "timeline": get_order_timeline(order),
        "created_at": normalize_datetime(
            order.created_at
        ).isoformat(),
        "updated_at": normalize_datetime(
            order.updated_at
        ).isoformat()
    }


def cancel_order(
    db: Session,
    user: User,
    order_id: str
):

    order = db.scalar(
        select(Order).where(
            Order.id == order_id,
            Order.user_id == user.id
        )
    )

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    current_status = calculate_order_status(order)

    if current_status == OrderStatus.CANCELLED.value:
        raise HTTPException(
            status_code=409,
            detail="Order is already cancelled"
        )

    if not can_cancel_order(order):
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Order can no longer be cancelled",
                "current_status": current_status
            }
        )

    cancelled_at = datetime.now(timezone.utc)

    result = db.execute(
        update(Order)
        .where(
            Order.id == order_id,
            Order.user_id == user.id,
            Order.status.in_([
                OrderStatus.PLACED.value,
                OrderStatus.ACCEPTED.value
            ]),
            Order.created_at >
            cancelled_at - timedelta(seconds=60)
        )
        .values(
            status=OrderStatus.CANCELLED.value,
            cancelled_at=cancelled_at,
            updated_at=cancelled_at
        )
        .execution_options(synchronize_session=False)
    )

    if result.rowcount != 1:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Order is no longer eligible for cancellation"
        )

    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "status": order.status,
        "total_amount": order.total_amount,
        "cancelled_at": normalize_datetime(
            order.cancelled_at
        ).isoformat(),
        "message": "Order cancelled successfully"
    }