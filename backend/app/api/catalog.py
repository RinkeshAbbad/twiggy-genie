from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import get_commerce_user
from app.models.catalog import Restaurant, Dish
from app.guardian.engine import GenieGuardian
from app.services.delivery import estimate_delivery
from app.services.discovery import search_restaurants
from app.services.menu import get_menu


router = APIRouter(
    prefix="/api/catalog",
    tags=["Food Marketplace"]
)


@router.get("/restaurants")
def restaurants(
    cuisine: str | None = None,
    db: Session = Depends(get_db),
    user=Depends(get_commerce_user)
):

    statement = select(Restaurant).where(
        Restaurant.city == user.city,
        Restaurant.is_open.is_(True)
    )

    if cuisine:
        statement = statement.where(
            Restaurant.cuisine.ilike(f"%{cuisine}%")
        )

    restaurants = db.scalars(
        statement.order_by(Restaurant.rating.desc())
    ).all()

    results = []

    for restaurant in restaurants:

        dishes = db.scalars(
            select(Dish).where(
                Dish.restaurant_id == restaurant.id
            )
        ).all()

        eligible = [
            dish for dish in dishes
            if GenieGuardian.validate_dish(
                dish,
                restaurant,
                user.diet,
                user.allergens
            ).allowed
        ]

        if not eligible:
            continue

        prices = [
            float(dish.price)
            for dish in eligible
        ]

        estimates = [
            estimate_delivery(
                user,
                restaurant,
                dish.prep_minutes
            )["eta_minutes"]
            for dish in eligible
        ]

        results.append({
            "id": restaurant.id,
            "name": restaurant.name,
            "city": restaurant.city,
            "cuisine": restaurant.cuisine,
            "rating": float(restaurant.rating),
            "price_band": restaurant.price_band,
            "starting_price": min(prices),
            "minimum_eta": min(estimates),
            "eligible_dishes": len(eligible),
            "is_open": restaurant.is_open
        })

    return {
        "city": user.city,
        "count": len(results),
        "restaurants": results
    }


@router.get("/dishes")
def dishes(
    query: str | None = None,
    cuisine: str | None = None,
    max_price: float | None = Query(None, gt=0),
    max_eta: int | None = Query(None, gt=0),
    min_rating: float | None = Query(None, ge=0, le=5),
    min_spice: int | None = Query(None, ge=0, le=5),
    limit: int = Query(30, ge=1, le=50),
    db: Session = Depends(get_db),
    user=Depends(get_commerce_user)
):

    results = search_restaurants(
        db,
        user,
        query=query,
        cuisine=cuisine,
        max_price=max_price,
        max_eta=max_eta,
        min_rating=min_rating,
        min_spice=min_spice,
        limit=limit
    )

    return {
        "count": len(results),
        "dishes": results
    }


@router.get("/restaurants/{restaurant_id}/menu")
def restaurant_menu(
    restaurant_id: str,
    db: Session = Depends(get_db),
    user=Depends(get_commerce_user)
):

    return get_menu(
        db,
        user,
        restaurant_id
    )


@router.get("/cuisines")
def cuisines(
    db: Session = Depends(get_db),
    user=Depends(get_commerce_user)
):

    statement = select(
        Restaurant.cuisine
    ).where(
        Restaurant.city == user.city,
        Restaurant.is_open.is_(True)
    ).distinct().order_by(
        Restaurant.cuisine
    )

    return {
        "cuisines": list(db.scalars(statement))
    }
