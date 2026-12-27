import re
import unicodedata


ALLERGEN_ALIASES = {
    "dairy": {
        "dairy", "milk", "lactose", "doodh",
        "cheese", "butter", "paneer", "दूध"
    },
    "egg": {
        "egg", "eggs", "anda", "ande", "अंडा"
    },
    "gluten": {
        "gluten", "wheat", "gehun", "maida", "गेहूं"
    },
    "peanut": {
        "peanut", "peanuts", "groundnut",
        "groundnuts", "moongfali", "mungfali",
        "मूंगफली"
    },
    "shellfish": {
        "shellfish", "shrimp", "shrimps",
        "prawn", "prawns", "crab", "lobster"
    },
    "soy": {
        "soy", "soya", "soybean",
        "soybeans", "tofu", "सोया"
    },
    "tree_nut": {
        "tree nut", "tree nuts", "almond",
        "almonds", "cashew", "cashews",
        "walnut", "walnuts", "kaju",
        "badam", "pistachio", "pistachios",
        "काजू", "बादाम"
    }
}


def normalize_text(value: str) -> str:

    value = unicodedata.normalize(
        "NFKC", value
    ).casefold().strip()

    value = re.sub(r"[_-]+", " ", value)

    return " ".join(value.split())


def normalize_allergens(values: list[str]) -> set[str]:

    normalized = set()

    for value in values:

        name = normalize_text(value)

        if not name:
            continue

        # Generic nut allergies are treated conservatively.
        if name in {"nut", "nuts", "all nuts"}:

            normalized.update({
                "peanut", "tree_nut"
            })

            continue

        matched = False

        for canonical, aliases in ALLERGEN_ALIASES.items():

            if name in aliases:

                normalized.add(canonical)
                matched = True
                break

        # Preserve unknown restrictions for further validation.
        if not matched:
            normalized.add(name)

    return normalized


def find_allergen_conflicts(
    user_allergens: list[str],
    dish_allergens: list[str]
) -> set[str]:

    return (
        normalize_allergens(user_allergens)
        & normalize_allergens(dish_allergens)
    )


def unsupported_allergens(values: list[str]) -> set[str]:

    return (
        normalize_allergens(values)
        - set(ALLERGEN_ALIASES)
    )
