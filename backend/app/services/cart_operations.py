from fastapi import HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.order_confirmation import OrderConfirmation

from app.services.cart_service import (
    add_to_cart,
    set_cart_quantity,
    remove_from_cart,
    clear_cart
)


def invalidate_confirmations(
    db: Session,
    user: User
):

    db.execute(
        update(OrderConfirmation)
        .where(
            OrderConfirmation.user_id == user.id,
            OrderConfirmation.used.is_(False)
        )
        .values(used=True)
        .execution_options(
            synchronize_session=False
        )
    )

    db.commit()


def manage_cart(
    db: Session,
    user: User,
    operation: str = "add",
    dish_id: str | None = None,
    quantity: int = 1
):

    if operation == "clear":

        result = clear_cart(
            db=db,
            user=user
        )

    else:

        if not dish_id or not dish_id.strip():
            raise HTTPException(
                status_code=400,
                detail="Dish ID is required"
            )

        if operation == "add":

            result = add_to_cart(
                db=db,
                user=user,
                dish_id=dish_id,
                quantity=quantity
            )

        elif operation == "set_quantity":

            result = set_cart_quantity(
                db=db,
                user=user,
                dish_id=dish_id,
                quantity=quantity
            )

        elif operation == "remove":

            result = remove_from_cart(
                db=db,
                user=user,
                dish_id=dish_id
            )

        else:

            raise HTTPException(
                status_code=400,
                detail="Unsupported cart operation"
            )

    invalidate_confirmations(
        db=db,
        user=user
    )

    return result