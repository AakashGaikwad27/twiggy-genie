ALLERGEN_ALIASES = {
    "peanuts": "peanut",
    "groundnut": "peanut",
    "groundnuts": "peanut",
    "eggs": "egg",
    "milk": "dairy",
    "soybean": "soy",
    "soybeans": "soy",
    "sesame seeds": "sesame",
    "tree nuts": "tree_nut",
    "tree nut": "tree_nut",
    "tree_nuts": "tree_nut",
    "shellfish": "shellfish",
    "wheat": "gluten",
    "soya": "soy",
    "milk products": "dairy",
}


def normalize_allergens(allergens: list[str]) -> list[str]:
    normalized = set()

    for allergen in allergens:
        value = allergen.strip().lower()

        if value:
            normalized.add(
                ALLERGEN_ALIASES.get(value, value)
            )

    return sorted(normalized)