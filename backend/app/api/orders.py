from fastapi import (
    APIRouter,
    Depends,
    Query,
    Path,
    status
)

from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User

from app.security.dependencies import (
    get_current_user
)

from app.schemas.order import PlaceOrderRequest

from app.services.order_service import (
    preview_order,
    place_order,
    track_order,
    cancel_order
)

from app.services.order_history_service import (
    list_user_orders
)


router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)


# ========================================
# ORDER HISTORY
# ========================================

@router.get("")
def get_user_orders(

    limit: int = Query(
        default=20,
        ge=1,
        le=100
    ),

    offset: int = Query(
        default=0,
        ge=0
    ),

    user: User = Depends(
        get_current_user
    ),

    db: Session = Depends(
        get_db
    )
):

    return list_user_orders(
        db=db,
        user=user,
        limit=limit,
        offset=offset
    )


# ========================================
# PREVIEW ORDER
# ========================================

@router.post("/preview")
def preview_user_order(

    user: User = Depends(
        get_current_user
    ),

    db: Session = Depends(
        get_db
    )
):

    return preview_order(
        db=db,
        user=user
    )


# ========================================
# PLACE ORDER
# ========================================

@router.post(
    "/place",
    status_code=status.HTTP_201_CREATED
)
def place_user_order(

    request: PlaceOrderRequest,

    user: User = Depends(
        get_current_user
    ),

    db: Session = Depends(
        get_db
    )
):

    return place_order(
        db=db,
        user=user,
        confirmation_id=request.confirmation_id,
        confirmed=request.confirmed,
        extra_confirmed=request.extra_confirmed
    )


# ========================================
# TRACK ORDER
# ========================================

@router.get("/{order_id}/track")
def track_user_order(

    order_id: str = Path(
        min_length=1,
        max_length=36
    ),

    user: User = Depends(
        get_current_user
    ),

    db: Session = Depends(
        get_db
    )
):

    return track_order(
        db=db,
        user=user,
        order_id=order_id
    )


# ========================================
# CANCEL ORDER
# ========================================

@router.post("/{order_id}/cancel")
def cancel_user_order(

    order_id: str = Path(
        min_length=1,
        max_length=36
    ),

    user: User = Depends(
        get_current_user
    ),

    db: Session = Depends(
        get_db
    )
):

    return cancel_order(
        db=db,
        user=user,
        order_id=order_id
    )