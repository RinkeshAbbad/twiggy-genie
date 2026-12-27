import re


FOOD_CATEGORIES = {
    "dessert": {
        "chocolate brownie",
        "fruit custard",
        "gulab jamun",
        "peanut chikki",
        "rasmalai"
    },
    "rice": {
        "jeera rice",
        "lemon rice",
        "egg fried rice",
        "schezwan fried rice"
    },
    "starter": {
        "chilli paneer",
        "fish fry",
        "medu vada",
        "veg manchurian"
    },
    "salad": {
        "paneer tikka salad",
        "quinoa salad",
        "sprouts chaat"
    },
    "snack": {
        "bhel puri",
        "dabeli",
        "pani puri",
        "vada pav"
    },
    "main": {
        "aloo paratha",
        "butter chicken",
        "chettinad chicken",
        "chicken kathi roll",
        "chole bhature",
        "crab masala",
        "dal makhani",
        "egg biryani",
        "grilled chicken bowl",
        "hyderabadi chicken biryani",
        "idli sambar",
        "kadai paneer",
        "kung pao chicken",
        "masala dosa",
        "millet khichdi",
        "mutton biryani",
        "mysore masala dosa",
        "paneer biryani",
        "paneer butter masala",
        "pav bhaji",
        "prawn curry",
        "rava upma",
        "rogan josh",
        "veg dum biryani",
        "veg hakka noodles",
        "veg thali"
    }
}


def base_dish_name(name):

    name = re.sub(
        r"\s*\([^)]*\)",
        "",
        name
    )

    name = re.sub(
        r"\s+(regular|large|special|combo)$",
        "",
        name,
        flags=re.IGNORECASE
    )

    return " ".join(name.lower().split())


def classify_dish(name):

    base = base_dish_name(name)

    for category, names in FOOD_CATEGORIES.items():

        if base in names:
            return category

    return "other"
