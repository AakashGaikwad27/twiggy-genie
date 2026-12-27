
from sqlalchemy import create_engine, select, func

from app.database import Base, engine as neon_engine
import app.models

# Existing SQLite database
sqlite_engine = create_engine("sqlite:///twiggy.db")

# Parent tables must be copied before dependent tables
TABLE_ORDER = [
    "users",
    "restaurants",
    "dishes",
    "carts",
    "cart_items",
    "order_confirmations",
    "orders",
    "order_items",
]


def migrate():
    print("\nStarting SQLite -> Neon migration")

    tables = {
        table.name: table
        for table in Base.metadata.sorted_tables
    }

    # Verify all expected tables exist in SQLAlchemy metadata
    for name in TABLE_ORDER:
        if name not in tables:
            raise RuntimeError(f"Missing model table: {name}")

    with sqlite_engine.connect() as source:
        with neon_engine.connect() as destination:

            # Read source counts
            source_counts = {}

            for name in TABLE_ORDER:
                table = tables[name]
                count = source.execute(
                    select(func.count()).select_from(table)
                ).scalar_one()

                source_counts[name] = count

            print("\nSQLite source records:")
            for name, count in source_counts.items():
                print(f"{name}: {count}")

            # Never overwrite existing Neon records
            for name in TABLE_ORDER:
                table = tables[name]
                count = destination.execute(
                    select(func.count()).select_from(table)
                ).scalar_one()

                if count != 0:
                    raise RuntimeError(
                        f"Neon table '{name}' is not empty "
                        f"({count} records). Migration stopped."
                    )

        # Copy all rows inside one PostgreSQL transaction
        with neon_engine.begin() as destination:
            for name in TABLE_ORDER:
                table = tables[name]

                rows = source.execute(
                    select(table)
                ).mappings().all()

                if rows:
                    destination.execute(
                        table.insert(),
                        [dict(row) for row in rows]
                    )

                print(f"Migrated {name}: {len(rows)} records")

    print("\nMigration completed. Verifying record counts...")

    with sqlite_engine.connect() as source:
        with neon_engine.connect() as destination:

            all_match = True

            for name in TABLE_ORDER:
                table = tables[name]

                source_count = source.execute(
                    select(func.count()).select_from(table)
                ).scalar_one()

                neon_count = destination.execute(
                    select(func.count()).select_from(table)
                ).scalar_one()

                status = "PASS" if source_count == neon_count else "FAIL"

                print(
                    f"{name}: SQLite={source_count}, "
                    f"Neon={neon_count} [{status}]"
                )

                if source_count != neon_count:
                    all_match = False

            if not all_match:
                raise RuntimeError("Record count verification failed.")

    print("\nALL RECORD COUNTS MATCHED!")
    print("SQLite source remains unchanged.")


if __name__ == "__main__":
    migrate()
