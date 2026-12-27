from collections import defaultdict
from sqlalchemy import select

from app.models.catalog import Dish, Restaurant
from app.guardian.runtime import RuntimeGuardian
from app.services.delivery import estimate_delivery
from app.optimizer.engine import optimize_meal


def plan_meal(
    db,
    user,
    constraints,
    min_items=2,
    max_items=4
):

    effective = RuntimeGuardian.effective_constraints(
        user, constraints
    )

    budget = effective.get("max_budget")

    if budget is None:
        budget = float(user.budget)

    statement = (
        select(Dish, Restaurant)
        .join(Restaurant)
        .where(
            Restaurant.city == user.city,
            Restaurant.is_open.is_(True),
            Dish.price <= budget
        )
    )

    groups = defaultdict(list)

    scanned = 0
    blocked = 0

    for dish, restaurant in db.execute(statement):

        scanned += 1

        violations = RuntimeGuardian.dish_violations(
            dish,
            restaurant,
            user,
            effective
        )

        if violations:
            blocked += 1
            continue

        delivery = estimate_delivery(
            user, restaurant, dish.prep_minutes
        )

        groups[restaurant.id].append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "restaurant_id": restaurant.id,
            "restaurant_name": restaurant.name,
            "price": float(dish.price),
            "rating": float(dish.rating),
            "veg_type": dish.veg_type,
            "jain_friendly": dish.jain_friendly,
            "allergens": list(dish.allergens),
            "spice_level": dish.spice_level,
            "eta_minutes": delivery["eta_minutes"]
        })

    plans = []

    for restaurant_id, candidates in groups.items():

        result = optimize_meal(
            candidates,
            budget=budget,
            min_items=min_items,
            max_items=max_items
        )

        if result["status"] == "SUCCESS":

            result["restaurant_id"] = restaurant_id

            result["restaurant_name"] = (
                candidates[0]["restaurant_name"]
            )

            plans.append(result)

    plans.sort(
        key=lambda plan: (
            -plan["optimization_score"],
            plan["eta_minutes"],
            plan["total"]
        )
    )

    return {
        "status": (
            "SUCCESS" if plans
            else "NO_FEASIBLE_MEAL"
        ),
        "constraints": effective,
        "dishes_scanned": scanned,
        "dishes_blocked": blocked,
        "eligible_dishes": scanned - blocked,
        "restaurants_evaluated": len(groups),
        "feasible_plans": len(plans),
        "best_plan": plans[0] if plans else None,
        "alternatives": plans[1:3]
    }
