from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.restaurant import Restaurant
from app.models.dish import Dish
from app.models.user import User

from app.services.food_safety import is_dish_safe
from app.services.delivery import (
    calculate_distance,
    calculate_delivery_eta
)


CITY_COORDINATES = {
    "Hyderabad": (17.3850, 78.4867),
    "Bengaluru": (12.9716, 77.5946),
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.6139, 77.2090),
    "Chennai": (13.0827, 80.2707),
    "Pune": (18.5204, 73.8567)
}


def search_restaurants(
    db: Session,
    user: User,
    query: str | None = None,
    cuisine: str | None = None,
    max_price: int | None = None,
    min_rating: float = 0,
    max_eta: int | None = None,
    min_spice: int = 0,
    limit: int = 10
):

    budget = min(
        user.budget,
        max_price if max_price is not None else user.budget
    )

    latitude = user.latitude
    longitude = user.longitude

    if latitude is None or longitude is None:
        latitude, longitude = CITY_COORDINATES[user.city]

    statement = select(Restaurant).where(
        Restaurant.city == user.city,
        Restaurant.is_open.is_(True),
        Restaurant.rating >= min_rating
    )

    if cuisine:
        statement = statement.where(
            Restaurant.cuisine.ilike(f"%{cuisine}%")
        )

    restaurants = db.scalars(statement).all()

    results = []

    for restaurant in restaurants:

        distance = calculate_distance(
            latitude,
            longitude,
            restaurant.lat,
            restaurant.lng
        )

        dishes = db.scalars(
            select(Dish).where(
                Dish.restaurant_id == restaurant.id,
                Dish.price <= budget,
                Dish.spice_level >= min_spice
            )
        ).all()

        matching_dishes = []

        for dish in dishes:

            if not is_dish_safe(
                dish,
                user.diet,
                user.allergens
            ):
                continue

            if query:
                keyword = query.strip().lower()

                searchable_text = " ".join([
                    restaurant.name,
                    restaurant.cuisine,
                    dish.name
                ]).lower()

                if keyword not in searchable_text:
                    continue

            eta = calculate_delivery_eta(
                distance,
                dish.prep_minutes
            )

            if max_eta is not None and eta > max_eta:
                continue

            matching_dishes.append({
                "dish_id": dish.id,
                "name": dish.name,
                "price": dish.price,
                "veg_type": dish.veg_type,
                "jain_friendly": dish.jain_friendly,
                "allergens": dish.allergens,
                "spice_level": dish.spice_level,
                "rating": dish.rating,
                "eta_minutes": eta
            })

        if not matching_dishes:
            continue

        matching_dishes.sort(
            key=lambda dish: (
                dish["eta_minutes"],
                dish["price"]
            )
        )

        results.append({
            "restaurant_id": restaurant.id,
            "name": restaurant.name,
            "city": restaurant.city,
            "cuisine": restaurant.cuisine,
            "rating": restaurant.rating,
            "is_open": restaurant.is_open,
            "distance_km": distance,
            "minimum_price": min(
                dish["price"]
                for dish in matching_dishes
            ),
            "minimum_eta": min(
                dish["eta_minutes"]
                for dish in matching_dishes
            ),
            "matching_dish_count": len(matching_dishes),
            "matching_dishes": matching_dishes[:5]
        })

    results.sort(
        key=lambda restaurant: (
            restaurant["minimum_eta"],
            -restaurant["rating"]
        )
    )

    return results[:limit]