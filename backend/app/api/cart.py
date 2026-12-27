from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.security.dependencies import get_current_user

from app.schemas.cart import (
    AddToCartRequest,
    UpdateCartQuantityRequest
)

from app.services.cart_service import view_cart
from app.services.cart_operations import manage_cart


router = APIRouter(
    prefix="/api/cart",
    tags=["Cart"]
)


@router.get("")
def get_user_cart(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return view_cart(
        db=db,
        user=user
    )


@router.post("/add")
def add_cart_item(
    request: AddToCartRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return manage_cart(
        db=db,
        user=user,
        operation="add",
        dish_id=request.dish_id,
        quantity=request.quantity
    )


@router.patch("/items/{dish_id}")
def update_cart_item_quantity(
    request: UpdateCartQuantityRequest,
    dish_id: str = Path(
        min_length=1,
        max_length=36
    ),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if request.quantity == 0:

        return manage_cart(
            db=db,
            user=user,
            operation="remove",
            dish_id=dish_id
        )

    return manage_cart(
        db=db,
        user=user,
        operation="set_quantity",
        dish_id=dish_id,
        quantity=request.quantity
    )


@router.delete("/items/{dish_id}")
def delete_cart_item(
    dish_id: str = Path(
        min_length=1,
        max_length=36
    ),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return manage_cart(
        db=db,
        user=user,
        operation="remove",
        dish_id=dish_id
    )


@router.delete("/clear")
def clear_user_cart(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return manage_cart(
        db=db,
        user=user,
        operation="clear"
    )