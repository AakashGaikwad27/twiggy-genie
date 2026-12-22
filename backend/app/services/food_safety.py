from app.models.dish import Dish
from app.services.preferences import normalize_allergens


def is_diet_compatible(dish: Dish, diet: str) -> bool:

    if diet == "jain":
        return (
            dish.veg_type == "veg"
            and dish.jain_friendly
        )

    if diet == "veg":
        return dish.veg_type == "veg"

    if diet == "eggetarian":
        return dish.veg_type in ("veg", "egg")

    if diet == "nonveg":
        return dish.veg_type in ("veg", "egg", "nonveg")

    return False


def get_allergen_conflicts(
    dish: Dish,
    user_allergens: list[str]
) -> list[str]:

    dish_allergens = set(
        normalize_allergens(dish.allergens or [])
    )

    restricted_allergens = set(
        normalize_allergens(user_allergens)
    )

    return sorted(
        dish_allergens.intersection(restricted_allergens)
    )


def is_dish_safe(
    dish: Dish,
    diet: str,
    allergens: list[str]
) -> bool:

    return (
        is_diet_compatible(dish, diet)
        and not get_allergen_conflicts(dish, allergens)
    )