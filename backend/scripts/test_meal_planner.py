import json
import time
import httpx

from uuid import UUID

from app.core.database import SessionLocal
from app.models.user import User
from app.optimizer.planner import plan_meal


with httpx.Client(
    base_url="http://127.0.0.1:5000"
) as client:

    response = client.post(
        "/api/eval/token",
        json={
            "city": "Pune",
            "diet": "veg",
            "allergens": ["peanut"],
            "budget": 600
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

    user = db.get(User, user_id)

    started = time.perf_counter()

    result = plan_meal(
        db,
        user,
        constraints={
            "max_budget": 600,
            "max_eta": 40,
            "allergens": ["cashews"]
        },
        min_items=2,
        max_items=4
    )

    elapsed = round(
        (time.perf_counter() - started) * 1000, 2
    )

    print(json.dumps(result, indent=2))

    assert result["status"] == "SUCCESS"
    print("PASS: Real meal plan generated")

    plan = result["best_plan"]

    assert plan["total"] <= 600
    print("PASS: Budget respected")

    assert plan["eta_minutes"] <= 40
    print("PASS: Delivery constraint respected")

    assert all(
        item["veg_type"] == "veg"
        for item in plan["items"]
    )
    print("PASS: Vegetarian restriction")

    assert all(
        "peanut" not in item["allergens"]
        for item in plan["items"]
    )
    print("PASS: Peanut restriction")

    assert all(
        "tree_nut" not in item["allergens"]
        for item in plan["items"]
    )
    print("PASS: Conversational allergen restriction")

    assert len({
        item["restaurant_id"]
        for item in plan["items"]
    }) == 1

    print("PASS: Single restaurant optimization")

    assert 2 <= plan["item_count"] <= 4
    print("PASS: Item count respected")

    impossible = plan_meal(
        db,
        user,
        {"max_budget": 1}
    )

    assert impossible["status"] == "NO_FEASIBLE_MEAL"
    print("PASS: Impossible meal handled")

    print(f"\nOptimization latency: {elapsed} ms")

    print("\nAll 9 meal planner checks passed.")
