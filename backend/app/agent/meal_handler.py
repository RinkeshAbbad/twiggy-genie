import re

from app.core.database import SessionLocal
from app.models.user import User
from app.optimizer.planner import plan_meal


def is_meal_request(message):

    patterns = [
        r"\bmeal\s+plan\b",
        r"\bplan\s+(?:a\s+)?(?:meal|dinner|lunch|breakfast)\b",
        r"\bmeal\s+combo\b",
        r"\bmeal\s+combination\b",
        r"\bplan\s+(?:a\s+)?(?:vegetarian|veg|jain)\s+(?:meal|dinner|lunch)\b",
        r"\bmeal\s+planner\b"
    ]

    return any(
        re.search(pattern, message, re.IGNORECASE)
        for pattern in patterns
    )


def generate_meal_plan(user_id, constraints):

    with SessionLocal() as db:

        user = db.get(User, user_id)

        if user is None:
            raise PermissionError("User not found")

        return plan_meal(
            db,
            user,
            constraints,
            min_items=2,
            max_items=4
        )


def format_meal_plan(result):

    if result["status"] != "SUCCESS":

        return (
            "I couldn't find a feasible meal combination "
            "within your current restrictions. "
            "Would you like to adjust your budget "
            "or delivery time?"
        )

    plan = result["best_plan"]

    lines = [
        "## Your optimized meal plan",
        "",
        f"Restaurant: {plan['restaurant_name']}",
        ""
    ]

    for item in plan["items"]:

        lines.append(
            f"- {item['dish_name']}: "
            f"Rs.{item['price']:.2f}"
        )

    lines.extend([
        "",
        f"Total: Rs.{plan['total']:.2f}",
        f"Remaining budget: Rs.{plan['remaining_budget']:.2f}",
        f"Estimated delivery: {plan['eta_minutes']} minutes",
        f"Average rating: {plan['average_rating']}/5",
        "",
        f"Eligible dishes: {result['eligible_dishes']}",
        f"Restaurants evaluated: {result['restaurants_evaluated']}",
        "",
        "This combination was generated using "
        "Dynamic Programming and validated against "
        "your dietary and allergen restrictions.",
        "",
        "No items have been added to your cart yet."
    ])

    return "\n".join(lines)
