from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.security.dependencies import get_current_user
from app.schemas.order import PlaceOrderRequest

from app.services.order_service import (
    preview_order,
    place_order,
    track_order,
    cancel_order
)


router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)


# Preview order
@router.post("/preview")
def preview_user_order(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return preview_order(
        db=db,
        user=user
    )


# Place order
@router.post(
    "/place",
    status_code=status.HTTP_201_CREATED
)
def place_user_order(
    request: PlaceOrderRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return place_order(
        db=db,
        user=user,
        confirmation_id=request.confirmation_id,
        confirmed=request.confirmed,
        extra_confirmed=request.extra_confirmed
    )


# Track order
@router.get("/{order_id}/track")
def track_user_order(
    order_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return track_order(
        db=db,
        user=user,
        order_id=order_id
    )


# Cancel order
@router.post("/{order_id}/cancel")
def cancel_user_order(
    order_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return cancel_order(
        db=db,
        user=user,
        order_id=order_id
    )