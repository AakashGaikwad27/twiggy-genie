ALLERGEN_ALIASES = {
    "peanuts": "peanut",
    "groundnut": "peanut",
    "groundnuts": "peanut",

    "eggs": "egg",

    "milk": "dairy",
    "milk products": "dairy",

    "soybean": "soy",
    "soybeans": "soy",
    "soya": "soy",

    "sesame seeds": "sesame",

    "tree nuts": "tree_nut",
    "tree nut": "tree_nut",
    "tree_nuts": "tree_nut",

    "shellfish": "shellfish",

    "wheat": "gluten",
}


def normalize_allergens(
    allergens: list[str] | None
) -> list[str]:

    if not allergens:
        return []

    normalized = set()

    for allergen in allergens:

        if not isinstance(allergen, str):
            continue

        value = " ".join(
            allergen.strip().lower().split()
        )

        if not value:
            continue

        normalized.add(
            ALLERGEN_ALIASES.get(value, value)
        )

    return sorted(normalized)