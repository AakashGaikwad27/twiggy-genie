from app.models.dish import Dish
from app.services.preferences import normalize_allergens


def is_diet_compatible(
    dish: Dish,
    diet: str
) -> bool:

    normalized_diet = (
        diet.strip().lower()
        if isinstance(diet, str)
        else ""
    )

    veg_type = (
        dish.veg_type.strip().lower()
        if isinstance(dish.veg_type, str)
        else ""
    )

    if normalized_diet == "jain":
        return (
            veg_type == "veg"
            and dish.jain_friendly is True
        )

    if normalized_diet == "veg":
        return veg_type == "veg"

    if normalized_diet == "eggetarian":
        return veg_type in ("veg", "egg")

    if normalized_diet == "nonveg":
        return veg_type in ("veg", "egg", "nonveg")

    return False


def get_allergen_conflicts(
    dish: Dish,
    user_allergens: list[str] | None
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
    allergens: list[str] | None
) -> bool:

    return (
        is_diet_compatible(dish, diet)
        and not get_allergen_conflicts(dish, allergens)
    )