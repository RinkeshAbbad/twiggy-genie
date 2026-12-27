import httpx
from uuid import UUID
from sqlalchemy import select

from app.core.database import SessionLocal
from app.core.security import decode_access_token
from app.models.user import User
from app.models.catalog import Dish, Restaurant
from app.services.discovery import search_restaurants
from app.services.cart import (
    add_to_cart, view_cart, CartError
)


profile = {
    "city": "Pune",
    "diet": "veg",
    "allergens": ["peanut"],
    "budget": 500
}

user_ids = []

for _ in range(2):
    response = httpx.post(
        "http://127.0.0.1:5000/api/eval/token",
        json=profile
    )
    response.raise_for_status()

    user_ids.append(UUID(decode_access_token(
        response.json()["token"]
    )))


with SessionLocal() as db:

    user1 = db.get(User, user_ids[0])
    user2 = db.get(User, user_ids[1])

    results = search_restaurants(
        db, user1, max_price=300, limit=1
    )

    assert results, "No compatible dishes found"

    dish_id = results[0]["dish_id"]

    result = add_to_cart(db, user1, dish_id, 1)
    assert result["item_count"] == 1
    print("PASS: Add item")

    result = add_to_cart(db, user1, dish_id, 2)
    assert result["item_count"] == 3
    print("PASS: Increase quantity")

    result = add_to_cart(
        db, user1, dish_id, 1, operation="set"
    )
    assert result["item_count"] == 1
    print("PASS: Modify quantity")

    assert view_cart(db, user2)["item_count"] == 0
    print("PASS: User cart isolation")

    assert result["total"] == results[0]["price"]
    print("PASS: Cart total calculation")

    unsafe_dish = db.scalar(
        select(Dish)
        .join(Restaurant)
        .where(
            Restaurant.city == "Pune",
            Restaurant.is_open.is_(True),
            Dish.veg_type == "nonveg"
        )
        .limit(1)
    )

    assert unsafe_dish is not None

    try:
        add_to_cart(db, user1, unsafe_dish.id)
    except CartError:
        print("PASS: Guardian blocked nonveg dish")
    else:
        raise AssertionError("Unsafe dish was accepted")

    try:
        add_to_cart(db, user1, dish_id, -1)
    except CartError:
        print("PASS: Invalid quantity rejected")
    else:
        raise AssertionError("Invalid quantity accepted")

    result = add_to_cart(
        db, user1, dish_id, operation="remove"
    )

    assert result["item_count"] == 0
    assert result["total"] == 0

    print("PASS: Remove item")

print("\nAll 8 cart checks passed.")
