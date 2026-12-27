import httpx

from uuid import UUID
from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.catalog import Dish, Restaurant
from app.guardian.runtime import (
    RuntimeGuardian,
    GuardianError
)


def expect_block(dish_id, constraints, label):

    try:
        RuntimeGuardian.validate_dish(
            user_id, dish_id, constraints
        )

    except GuardianError as error:
        print("PASS:", label, "|", error)

    else:
        raise AssertionError(label)


with httpx.Client(
    base_url="http://127.0.0.1:5000"
) as client:

    response = client.post(
        "/api/eval/token",
        json={
            "city": "Pune",
            "diet": "nonveg",
            "allergens": [],
            "budget": 500
        }
    )

    response.raise_for_status()

    token = response.json()["token"]

    profile = client.get(
        "/api/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    profile.raise_for_status()

    user_id = UUID(profile.json()["id"])


with SessionLocal() as db:

    rows = db.execute(
        select(Dish, Restaurant)
        .join(Restaurant)
        .where(
            Restaurant.city == "Pune",
            Restaurant.is_open.is_(True)
        )
    ).all()

    nonveg = next(
        d for d, r in rows
        if d.veg_type == "nonveg"
    )

    nonjain = next(
        d for d, r in rows
        if d.veg_type == "veg"
        and not d.jain_friendly
    )

    peanut = next(
        d for d, r in rows
        if "peanut" in d.allergens
    )

    expensive = next(
        d for d, r in rows
        if d.price > 300
    )

    mild = next(
        d for d, r in rows
        if d.spice_level < 3
    )

    safe = next(
        d for d, r in rows
        if d.veg_type == "veg"
        and d.jain_friendly
        and "peanut" not in d.allergens
    )


expect_block(
    nonveg.id,
    {"diet": "veg"},
    "Conversational vegetarian restriction"
)

expect_block(
    nonjain.id,
    {"diet": "jain"},
    "Conversational Jain restriction"
)

expect_block(
    peanut.id,
    {"allergens": ["peanuts"]},
    "Conversational peanut restriction"
)

expect_block(
    expensive.id,
    {"max_budget": 300},
    "Budget restriction"
)

expect_block(
    mild.id,
    {"min_spice": 3},
    "Spice restriction"
)

assert RuntimeGuardian.validate_dish(
    user_id,
    safe.id,
    {
        "diet": "jain",
        "allergens": ["peanut"]
    }
)

print("PASS: Compatible dish allowed")

expect_block(
    safe.id,
    {"allergens": ["sesame"]},
    "Unsupported allergen fails closed"
)

try:
    RuntimeGuardian.validate_cart(user_id, {})

except GuardianError:
    print("PASS: Empty checkout blocked")

else:
    raise AssertionError("Empty cart allowed")

print("\nAll 8 runtime Guardian checks passed.")
