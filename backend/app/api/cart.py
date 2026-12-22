from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.security.dependencies import get_current_user
from app.schemas.cart import AddToCartRequest

from app.services.cart_service import (
    add_to_cart,
    view_cart,
    remove_from_cart,
    clear_cart
)


router = APIRouter(
    prefix="/api/cart",
    tags=["Cart"]
)


@router.get("")
def get_user_cart(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return view_cart(db, user)


@router.post("/add")
def add_cart_item(
    request: AddToCartRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return add_to_cart(
        db=db,
        user=user,
        dish_id=request.dish_id,
        quantity=request.quantity
    )


@router.delete("/items/{dish_id}")
def delete_cart_item(
    dish_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return remove_from_cart(
        db=db,
        user=user,
        dish_id=dish_id
    )


@router.delete("/clear")
def clear_user_cart(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return clear_cart(db, user)