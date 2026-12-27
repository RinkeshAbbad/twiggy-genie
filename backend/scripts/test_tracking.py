import httpx

from uuid import UUID
from datetime import datetime, timedelta, timezone

from app.core.database import SessionLocal
from app.core.security import decode_access_token
from app.models.user import User
from app.models.order import Order
from app.services.discovery import search_restaurants
from app.services.cart import add_to_cart
from app.services.orders import (
    preview_order, place_order, OrderError
)
from app.services.tracking import track_order, cancel_order


def create_user():

    response = httpx.post(
        "http://127.0.0.1:5000/api/eval/token",
        json={
            "city": "Pune",
            "diet": "veg",
            "allergens": ["peanut"],
            "budget": 500,
            "address": "Test address, Pune"
        }
    )

    response.raise_for_status()

    return UUID(
        decode_access_token(response.json()["token"])
    )


user1_id = create_user()
user2_id = create_user()


with SessionLocal() as db:

    user1 = db.get(User, user1_id)
    user2 = db.get(User, user2_id)

    dish = search_restaurants(
        db, user1, max_price=300, limit=1
    )[0]

    def create_order():

        add_to_cart(db, user1, dish["dish_id"])

        preview = preview_order(db, user1)

        result = place_order(
            db, user1, preview["confirmation_id"]
        )

        return result["order_id"]

    order_id = create_order()

    stages = [
        (0, "PLACED"),
        (12, "ACCEPTED"),
        (25, "PREPARING"),
        (50, "OUT_FOR_DELIVERY"),
        (95, "DELIVERED"),
    ]

    for seconds, expected in stages:

        order = db.get(Order, UUID(order_id))

        order.created_at = (
            datetime.now(timezone.utc)
            - timedelta(seconds=seconds)
        )

        db.commit()

        result = track_order(db, user1, order_id)

        assert result["status"] == expected

        print(f"PASS: {expected}")

    try:
        track_order(db, user2, order_id)
    except OrderError:
        print("PASS: Cross-user tracking blocked")
    else:
        raise AssertionError("User isolation failed")

    try:
        cancel_order(db, user1, order_id)
    except OrderError:
        print("PASS: Delivered order cancellation blocked")
    else:
        raise AssertionError("Invalid cancellation accepted")

    new_order_id = create_order()

    result = cancel_order(
        db, user1, new_order_id
    )

    assert result["status"] == "CANCELLED"

    print("PASS: Early cancellation")

    result = track_order(
        db, user1, new_order_id
    )

    assert result["status"] == "CANCELLED"

    print("PASS: Cancellation remains permanent")

print("\nAll 9 tracking tests passed.")
