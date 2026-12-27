import httpx

from uuid import UUID, uuid4
from datetime import datetime, timedelta, timezone

from app.core.database import SessionLocal
from app.core.security import decode_access_token
from app.models.user import User
from app.models.order import Order, OrderConfirmation
from app.services.discovery import search_restaurants
from app.services.cart import add_to_cart, view_cart
from app.services.orders import (
    preview_order, place_order, OrderError
)


def expect_rejection(label, action, expected):

    try:
        action()
    except OrderError as error:
        assert expected.lower() in str(error).lower(), str(error)
        print(f"PASS: {label}")
    else:
        raise AssertionError(f"FAILED: {label}")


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

    results = search_restaurants(
        db, user1, max_price=300, limit=1
    )

    assert results, "No compatible dishes found"

    dish_id = results[0]["dish_id"]
    price = results[0]["price"]

    # Test 1: Empty cart
    expect_rejection(
        "Empty cart rejected",
        lambda: preview_order(db, user1),
        "empty"
    )

    add_to_cart(db, user1, dish_id, 1)

    # Test 2: Invalid confirmation
    expect_rejection(
        "Invalid confirmation rejected",
        lambda: place_order(db, user1, str(uuid4())),
        "invalid confirmation"
    )

    preview = preview_order(db, user1)
    confirmation_id = preview["confirmation_id"]

    # Test 3: Cross-user confirmation
    expect_rejection(
        "Cross-user confirmation rejected",
        lambda: place_order(db, user2, confirmation_id),
        "invalid confirmation"
    )

    # Test 4: Cart modification
    add_to_cart(db, user1, dish_id, 1)

    expect_rejection(
        "Modified cart rejected",
        lambda: place_order(db, user1, confirmation_id),
        "changed"
    )

    # Test 5: Expired confirmation
    preview = preview_order(db, user1)

    confirmation = db.get(
        OrderConfirmation,
        UUID(preview["confirmation_id"])
    )

    confirmation.expires_at = (
        datetime.now(timezone.utc)
        - timedelta(minutes=1)
    )

    db.commit()

    expect_rejection(
        "Expired confirmation rejected",
        lambda: place_order(
            db, user1, preview["confirmation_id"]
        ),
        "expired"
    )

    # Test 6: Valid confirmation
    preview = preview_order(db, user1)
    confirmation_id = preview["confirmation_id"]

    result = place_order(
        db, user1, confirmation_id
    )

    assert result["status"] == "PLACED"
    assert result["total"] == round(price * 2, 2)

    order = db.get(Order, UUID(result["order_id"]))

    assert order is not None
    assert order.user_id == user1.id

    print("PASS: Valid order placed")

    # Test 7: Replay attack
    expect_rejection(
        "Reused confirmation rejected",
        lambda: place_order(db, user1, confirmation_id),
        "already used"
    )

    # Test 8: Cart clearance
    assert view_cart(db, user1)["item_count"] == 0

    print("PASS: Cart cleared after purchase")

    # Test 9: High-value order
    quantity = int(2000 // price) + 1

    assert quantity <= 50

    add_to_cart(db, user1, dish_id, quantity)

    preview = preview_order(db, user1)

    assert preview["double_confirmation_required"]

    first = place_order(
        db, user1, preview["confirmation_id"]
    )

    assert first["status"] == "SECOND_CONFIRMATION_REQUIRED"
    assert view_cart(db, user1)["item_count"] == quantity

    second = place_order(
        db, user1, first["confirmation_id"]
    )

    assert second["status"] == "PLACED"
    assert second["total"] > 2000
    assert view_cart(db, user1)["item_count"] == 0

    print("PASS: High-value double confirmation")

print("\nAll 9 order security tests passed.")
