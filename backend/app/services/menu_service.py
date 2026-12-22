from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.restaurant import Restaurant
from app.models.dish import Dish
from app.models.user import User

from app.services.food_safety import (
    is_diet_compatible,
    get_allergen_conflicts
)

from app.services.delivery import (
    calculate_distance,
    calculate_delivery_eta
)

from app.services.restaurant_service import CITY_COORDINATES


def get_menu(
    db: Session,
    user: User,
    restaurant_id: str,
    compatible_only: bool = True,
    max_price: int | None = None
):

    restaurant = db.get(Restaurant, restaurant_id)

    if not restaurant or restaurant.city != user.city:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found in your city"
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

    budget = min(
        user.budget,
        max_price if max_price is not None else user.budget
    )

    dishes = db.scalars(
        select(Dish).where(
            Dish.restaurant_id == restaurant_id
        )
    ).all()

    menu = []

    for dish in dishes:

        diet_compatible = is_diet_compatible(
            dish,
            user.diet
        )

        allergen_conflicts = get_allergen_conflicts(
            dish,
            user.allergens
        )

        within_budget = dish.price <= budget

        compatible = (
            diet_compatible
            and not allergen_conflicts
            and within_budget
        )

        if compatible_only and not compatible:
            continue

        menu.append({
            "dish_id": dish.id,
            "name": dish.name,
            "price": dish.price,
            "veg_type": dish.veg_type,
            "jain_friendly": dish.jain_friendly,
            "spice_level": dish.spice_level,
            "allergens": dish.allergens,
            "rating": dish.rating,
            "prep_minutes": dish.prep_minutes,
            "eta_minutes": calculate_delivery_eta(
                distance,
                dish.prep_minutes
            ),
            "diet_compatible": diet_compatible,
            "allergen_conflicts": allergen_conflicts,
            "within_budget": within_budget,
            "compatible": compatible,
            "can_order": compatible and restaurant.is_open
        })

    menu.sort(
        key=lambda dish: (
            not dish["compatible"],
            dish["price"],
            -dish["rating"]
        )
    )

    return {
        "restaurant_id": restaurant.id,
        "restaurant_name": restaurant.name,
        "city": restaurant.city,
        "cuisine": restaurant.cuisine,
        "rating": restaurant.rating,
        "is_open": restaurant.is_open,
        "distance_km": distance,
        "budget": budget,
        "total_dishes": len(dishes),
        "returned_dishes": len(menu),
        "menu": menu
    }