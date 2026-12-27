from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.catalog import Restaurant, Dish
from app.guardian.engine import GenieGuardian
from app.services.delivery import estimate_delivery


def delivery_category(eta):
    if eta <= 20:
        return "Express"
    if eta <= 30:
        return "Fast"
    if eta <= 45:
        return "Standard"
    return "Extended"


def search_restaurants(
    db: Session,
    user,
    cuisine=None,
    max_price=None,
    max_eta=None,
    min_rating=None,
    min_spice=None,
    query=None,
    limit=10,
):

    statement = (
        select(Dish, Restaurant)
        .join(Restaurant)
        .where(
            Restaurant.city == user.city,
            Restaurant.is_open.is_(True)
        )
    )

    from app.services.search_terms import search_terms
    query, cuisine, jain, veg, gluten = search_terms(query, cuisine)
    if jain or veg:
        statement = statement.where(Dish.veg_type == "veg")
    if jain:
        statement = statement.where(Dish.jain_friendly.is_(True))
    if cuisine:
        statement = statement.where(
            Restaurant.cuisine.ilike(f"%{cuisine}%")
        )

    if query:
        statement = statement.where(
            Dish.name.ilike(f"%{query}%")
        )

    if max_price is not None:
        statement = statement.where(
            Dish.price <= max_price
        )

    if min_rating is not None:
        statement = statement.where(
            Restaurant.rating >= min_rating
        )

    if min_spice is not None:
        statement = statement.where(
            Dish.spice_level >= min_spice
        )

    results = []

    for dish, restaurant in db.execute(statement):

        decision = GenieGuardian.validate_dish(
            dish,
            restaurant,
            user.diet,
            user.allergens
        )

        if gluten and (dish.allergens is None or "gluten" in dish.allergens):
            continue
        if not decision.allowed:
            continue

        delivery = estimate_delivery(
            user,
            restaurant,
            dish.prep_minutes
        )

        eta = delivery["eta_minutes"]

        if max_eta is not None and eta > max_eta:
            continue

        results.append({
            "restaurant_id": restaurant.id,
            "restaurant_name": restaurant.name,
            "cuisine": restaurant.cuisine,
            "restaurant_rating": restaurant.rating,
            "dish_id": dish.id,
            "dish_name": dish.name,
            "price": float(dish.price),
            "diet": dish.veg_type,
            "allergens": dish.allergens,
            "spice_level": dish.spice_level,
            "dish_rating": dish.rating,
            "eta_minutes": eta,
            "distance_km": delivery["distance_km"],
            "delivery_category": delivery_category(eta),
            "approximate_location": delivery[
                "approximate_location"
            ],
        })

    results.sort(
        key=lambda item: (
            item["eta_minutes"],
            -item["dish_rating"],
            item["price"],
            item["dish_id"],
        )
    )

    return results[:limit]
