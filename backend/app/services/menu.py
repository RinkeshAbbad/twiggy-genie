from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.catalog import Restaurant, Dish
from app.guardian.engine import GenieGuardian
from app.services.delivery import estimate_delivery
from app.services.discovery import delivery_category


def get_menu(
    db: Session,
    user,
    restaurant_id: str,
    max_price=None,
    max_eta=None,
):

    restaurant = db.get(Restaurant, restaurant_id)

    if restaurant is None or restaurant.city != user.city:
        return {"error": "Restaurant not found"}

    if not restaurant.is_open:
        return {"error": "Restaurant is closed"}

    dishes = db.scalars(
        select(Dish).where(
            Dish.restaurant_id == restaurant_id
        )
    ).all()

    menu = []
    blocked_count = 0

    for dish in dishes:

        decision = GenieGuardian.validate_dish(
            dish,
            restaurant,
            user.diet,
            user.allergens
        )

        if not decision.allowed:
            blocked_count += 1
            continue

        delivery = estimate_delivery(
            user,
            restaurant,
            dish.prep_minutes
        )

        if max_price is not None and dish.price > max_price:
            continue

        if max_eta is not None and delivery["eta_minutes"] > max_eta:
            continue

        menu.append({
            "dish_id": dish.id,
            "name": dish.name,
            "price": float(dish.price),
            "veg_type": dish.veg_type,
            "jain_friendly": dish.jain_friendly,
            "allergens": dish.allergens,
            "spice_level": dish.spice_level,
            "rating": dish.rating,
            "eta_minutes": delivery["eta_minutes"],
            "delivery_category": delivery_category(
                delivery["eta_minutes"]
            ),
            "approximate_location": delivery[
                "approximate_location"
            ],
        })

    menu.sort(
        key=lambda item: (
            item["eta_minutes"],
            -item["rating"],
            item["dish_id"],
        )
    )

    return {
        "restaurant_id": restaurant.id,
        "restaurant_name": restaurant.name,
        "cuisine": restaurant.cuisine,
        "rating": restaurant.rating,
        "total_dishes": len(dishes),
        "matching_dishes": len(menu),
        "guardian_blocked": blocked_count,
        "menu": menu,
    }
