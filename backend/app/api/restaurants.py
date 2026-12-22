from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.security.dependencies import get_current_user
from app.services.restaurant_service import search_restaurants
from app.services.menu_service import get_menu

router = APIRouter(
    prefix="/api/restaurants",
    tags=["Restaurants"]
)


@router.get("/search")
def search(
    query: str | None = None,
    cuisine: str | None = None,
    max_price: int | None = Query(default=None, gt=0),
    min_rating: float = Query(default=0, ge=0, le=5),
    max_eta: int | None = Query(default=None, gt=0),
    min_spice: int = Query(default=0, ge=0, le=5),
    limit: int = Query(default=10, ge=1, le=50),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    results = search_restaurants(
        db=db,
        user=user,
        query=query,
        cuisine=cuisine,
        max_price=max_price,
        min_rating=min_rating,
        max_eta=max_eta,
        min_spice=min_spice,
        limit=limit
    )

    return {
        "city": user.city,
        "diet": user.diet,
        "allergens": user.allergens,
        "budget": min(
            user.budget,
            max_price if max_price is not None
            else user.budget
        ),
        "count": len(results),
        "restaurants": results
    }
    
@router.get("/{restaurant_id}/menu")
def restaurant_menu(
    restaurant_id: str,
    compatible_only: bool = True,
    max_price: int | None = Query(
        default=None,
        gt=0
    ),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return get_menu(
        db=db,
        user=user,
        restaurant_id=restaurant_id,
        compatible_only=compatible_only,
        max_price=max_price
    )