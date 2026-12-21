import json
from pathlib import Path

from sqlalchemy import select, func

from app.database import SessionLocal
from app.init_db import init_db
from app.models.restaurant import Restaurant
from app.models.dish import Dish


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET_DIR = PROJECT_ROOT / "dataset"


def load_json(filename):
    file_path = DATASET_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset file not found: {file_path}"
        )

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def seed_data():

    init_db()

    restaurants = load_json("restaurants.json")
    dishes = load_json("dishes.json")

    print(f"Restaurants in dataset: {len(restaurants)}")
    print(f"Dishes in dataset: {len(dishes)}")

    with SessionLocal() as db:

        try:

            for item in restaurants:

                restaurant = Restaurant(
                    id=item["id"],
                    name=item["name"],
                    city=item["city"],
                    cuisine=item["cuisine"],
                    description=item["description"],
                    lat=item["lat"],
                    lng=item["lng"],
                    rating=item["rating"],
                    open_hours=item["open_hours"],
                    is_open=item["is_open"],
                    price_band=item["price_band"]
                )

                db.merge(restaurant)

            db.flush()

            for item in dishes:

                dish = Dish(
                    id=item["id"],
                    restaurant_id=item["restaurant_id"],
                    name=item["name"],
                    veg_type=item["veg_type"],
                    jain_friendly=item["jain_friendly"],
                    spice_level=item["spice_level"],
                    allergens=item["allergens"],
                    price=item["price"],
                    prep_minutes=item["prep_minutes"],
                    rating=item["rating"]
                )

                db.merge(dish)

            db.commit()

            restaurant_count = db.scalar(
                select(func.count()).select_from(Restaurant)
            )

            dish_count = db.scalar(
                select(func.count()).select_from(Dish)
            )

            print("\nDataset imported successfully!")
            print(f"Total restaurants: {restaurant_count}")
            print(f"Total dishes: {dish_count}")

        except Exception:

            db.rollback()
            raise


if __name__ == "__main__":
    seed_data()