from decimal import Decimal
from collections import defaultdict

from app.optimizer.categories import (
    classify_dish,
    base_dish_name
)


CATEGORY_BITS = {
    "main": 1,
    "rice": 2,
    "starter": 4,
    "salad": 8,
    "snack": 16,
    "dessert": 32,
    "other": 64
}


def to_paise(value):

    return int(Decimal(str(value)) * 100)


def optimize_meal(
    candidates,
    budget,
    min_items=2,
    max_items=4
):

    if not 1 <= min_items <= max_items <= 10:
        raise ValueError("Invalid item limits")

    budget_paise = to_paise(budget)

    if not 0 < budget_paise <= 1000000:
        raise ValueError("Invalid optimizer budget")

    groups = defaultdict(list)

    for original in candidates:

        dish = dict(original)

        dish["category"] = classify_dish(
            dish["dish_name"]
        )

        groups[
            base_dish_name(dish["dish_name"])
        ].append(dish)

    # State:
    # (cost, count, category mask)
    #
    # Value:
    # (quality score, selected dishes)

    dp = {(0, 0, 0): (0.0, [])}

    for variants in groups.values():

        updated = dict(dp)

        for dish in variants:

            cost = to_paise(dish["price"])

            if cost <= 0 or cost > budget_paise:
                continue

            category = dish["category"]

            bit = CATEGORY_BITS[category]

            rating = float(
                dish.get(
                    "dish_rating",
                    dish.get("rating", 0)
                )
            )

            eta = float(dish["eta_minutes"])

            score = rating * 10 - eta * 0.2

            for (spent, count, mask), value in dp.items():

                quality, items = value

                new_cost = spent + cost

                if new_cost > budget_paise:
                    continue

                if count >= max_items:
                    continue

                # Maximum one dessert.
                if category == "dessert" and mask & bit:
                    continue

                # Reward a new food category.
                diversity_bonus = (
                    12 if not mask & bit else 0
                )

                new_score = (
                    quality
                    + score
                    + diversity_bonus
                )

                key = (
                    new_cost,
                    count + 1,
                    mask | bit
                )

                previous = updated.get(key)

                if previous is None or new_score > previous[0]:

                    updated[key] = (
                        new_score,
                        items + [dish]
                    )

        dp = updated

    feasible = []

    for (cost, count, mask), value in dp.items():

        if not min_items <= count <= max_items:
            continue

        # A meal must contain a main course.
        if not mask & CATEGORY_BITS["main"]:
            continue

        quality, items = value

        feasible.append(
            (cost, count, quality, items)
        )

    if not feasible:

        return {
            "status": "NO_FEASIBLE_MEAL",
            "items": []
        }

    cost, count, quality, items = max(
        feasible,
        key=lambda x: (x[2], -x[0])
    )

    return {
        "status": "SUCCESS",
        "items": items,
        "item_count": count,
        "total": cost / 100,
        "budget": float(budget),
        "remaining_budget": (
            budget_paise - cost
        ) / 100,
        "budget_utilization": round(
            cost / budget_paise * 100, 2
        ),
        "eta_minutes": max(
            item["eta_minutes"]
            for item in items
        ),
        "average_rating": round(
            sum(
                float(
                    item.get(
                        "dish_rating",
                        item.get("rating", 0)
                    )
                )
                for item in items
            ) / count,
            2
        ),
        "categories": sorted({
            item["category"]
            for item in items
        }),
        "optimization_score": round(quality, 2),
        "algorithm": "Category-aware Grouped Knapsack DP"
    }
