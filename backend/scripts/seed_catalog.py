import json
from pathlib import Path

from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert

from app.core.database import SessionLocal
from app.models.catalog import Restaurant, Dish


DATA_DIR = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "twiggy_genie_v1"
)


def load_json(filename):
    with open(DATA_DIR / filename, encoding="utf-8") as file:
        return json.load(file)


def validate_dataset(restaurants, dishes):
    restaurant_ids = {r["id"] for r in restaurants}
    dish_ids = {d["id"] for d in dishes}

    if len(restaurants) != 120:
        raise ValueError("Expected 120 restaurants")

    if len(dishes) != 3000:
        raise ValueError("Expected 3000 dishes")

    if len(restaurant_ids) != len(restaurants):
        raise ValueError("Duplicate restaurant IDs")

    if len(dish_ids) != len(dishes):
        raise ValueError("Duplicate dish IDs")

    for dish in dishes:
        if dish["restaurant_id"] not in restaurant_ids:
            raise ValueError(
                f"Invalid restaurant reference: {dish['id']}"
            )

    print("Dataset validation passed.")


def upsert(db, model, records):
    statement = insert(model).values(records)

    updates = {
        column.name: statement.excluded[column.name]
        for column in model.__table__.columns
        if column.name != "id"
    }

    statement = statement.on_conflict_do_update(
        index_elements=["id"],
        set_=updates
    )

    db.execute(statement)


def seed():
    restaurants = load_json("restaurants.json")
    dishes = load_json("dishes.json")

    validate_dataset(restaurants, dishes)

    with SessionLocal.begin() as db:
        upsert(db, Restaurant, restaurants)

        for start in range(0, len(dishes), 500):
            upsert(db, Dish, dishes[start:start + 500])

    with SessionLocal() as db:
        restaurant_count = db.scalar(
            select(func.count()).select_from(Restaurant)
        )

        dish_count = db.scalar(
            select(func.count()).select_from(Dish)
        )

    print("Import completed successfully.")
    print(f"Restaurants: {restaurant_count}")
    print(f"Dishes: {dish_count}")


if __name__ == "__main__":
    seed()
