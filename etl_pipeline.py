"""CSV-to-PostgreSQL ETL pipeline for the Sales & Dispatch portfolio project."""

from pathlib import Path
import os
import sys

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, URL

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

def read_csv(filename: str) -> pd.DataFrame:
    """Read a source CSV and remove exact duplicate rows."""
    path = DATA_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Required source file not found: {path}")
    return pd.read_csv(path).drop_duplicates()

def build_engine():
    """Create a PostgreSQL connection using values from .env."""
    load_dotenv(ROOT / ".env")
    required = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise ValueError(
            f"Missing database settings: {', '.join(missing)}. "
            "Copy .env.example to .env and fill in your local settings."
        )

    url = URL.create(
        "postgresql+psycopg2",
        username=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        database=os.environ["DB_NAME"],
    )
    return create_engine(url)

def transform_data():
    """Extract CSV files, validate key fields and calculate derived metrics."""
    customers = read_csv("customers.csv")
    orders = read_csv("sales_orders.csv")
    trucks = read_csv("truck_movements.csv")
    weights = read_csv("weighbridge.csv")

    # Parse dates/timestamps; invalid values become NaT and are rejected below.
    orders["order_date"] = pd.to_datetime(
        orders["order_date"], errors="coerce"
    ).dt.date

    for col in ["in_time", "out_time"]:
        trucks[col] = pd.to_datetime(trucks[col], errors="coerce")

    for col in ["gross_weight_kg", "tare_weight_kg"]:
        weights[col] = pd.to_numeric(weights[col], errors="coerce")

    orders["ordered_quantity_kg"] = pd.to_numeric(
        orders["ordered_quantity_kg"], errors="coerce"
    )

    # Basic required-field validation.
    customers = customers.dropna(subset=["customer_id", "customer_name"])
    orders = orders.dropna(
        subset=["order_id", "customer_id", "order_date", "ordered_quantity_kg"]
    )
    trucks = trucks.dropna(
        subset=["movement_id", "order_id", "truck_number", "in_time"]
    )
    weights = weights.dropna(
        subset=["weighment_id", "movement_id",
                "gross_weight_kg", "tare_weight_kg"]
    )

    # Reject invalid quantities and physically impossible negative net weights.
    orders = orders[orders["ordered_quantity_kg"] >= 0].copy()
    weights = weights[
        (weights["gross_weight_kg"] >= 0)
        & (weights["tare_weight_kg"] >= 0)
        & (weights["gross_weight_kg"] >= weights["tare_weight_kg"])
    ].copy()

    # Calculate net weight and dispatch quantity.
    weights["net_weight_kg"] = (
        weights["gross_weight_kg"] - weights["tare_weight_kg"]
    )
    weights["dispatch_tonnes"] = weights["net_weight_kg"] / 1000

    # Calculate elapsed time only where the truck has an exit timestamp.
    trucks["turnaround_minutes"] = (
        trucks["out_time"] - trucks["in_time"]
    ).dt.total_seconds() / 60

    # Negative turnaround indicates invalid source timestamps.
    trucks.loc[trucks["turnaround_minutes"] < 0, "turnaround_minutes"] = pd.NA

    return customers, orders, trucks, weights

def load_data(engine, datasets):
    """Load transformed datasets into PostgreSQL staging tables."""
    table_names = [
        "stg_customers",
        "stg_sales_orders",
        "stg_truck_movements",
        "stg_weighbridge",
    ]
    with engine.begin() as connection:
        for frame, table in zip(datasets, table_names):
            frame.to_sql(
                table,
                con=connection,
                if_exists="replace",
                index=False,
                method="multi",
                chunksize=500,
            )
            print(f"Loaded {len(frame)} rows into {table}")

def main():
    try:
        datasets = transform_data()
        engine = build_engine()
        load_data(engine, datasets)
        print("ETL pipeline completed successfully.")
    except Exception as exc:
        print(f"ETL pipeline failed: {exc}", file=sys.stderr)
        raise

if __name__ == "__main__":
    main()
