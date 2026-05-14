"""
SQLite database helpers for the product price monitoring project.

SQLAlchemy is used so the database layer looks similar to what production
projects use, while still keeping the implementation simple for beginners.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from sqlalchemy import Column, DateTime, Float, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_FILE = PROJECT_ROOT / "database" / "products.db"
CLEAN_DATA_FILE = PROJECT_ROOT / "data" / "processed" / "books_cleaned.csv"
DATABASE_URL = f"sqlite:///{DATABASE_FILE}"

Base = declarative_base()


class Product(Base):
    """Database table for monitored competitor products."""

    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    availability = Column(String, nullable=False)
    rating = Column(Integer, nullable=False)
    product_url = Column(String, nullable=False, unique=True)
    scraped_at = Column(DateTime, nullable=False)


def get_engine():
    """Create the SQLite engine and ensure the database folder exists."""
    DATABASE_FILE.parent.mkdir(parents=True, exist_ok=True)
    return create_engine(DATABASE_URL, echo=False, future=True)


def create_tables() -> None:
    """Create database tables if they do not already exist."""
    engine = get_engine()
    Base.metadata.create_all(engine)


def load_clean_data(clean_file: Path = CLEAN_DATA_FILE) -> pd.DataFrame:
    """Read the cleaned CSV that will be inserted into SQLite."""
    if not clean_file.exists():
        raise FileNotFoundError(
            f"Cleaned data file not found: {clean_file}. Run `python scraper/clean.py` first."
        )
    return pd.read_csv(clean_file)


def save_products_to_db(df: pd.DataFrame) -> int:
    """Replace current product rows with the latest cleaned scrape results."""
    create_tables()
    engine = get_engine()
    Session = sessionmaker(bind=engine, future=True)
    scraped_at = datetime.now(timezone.utc).replace(tzinfo=None)

    with Session() as session:
        # For this assignment, replacing the latest snapshot keeps the dashboard simple.
        session.query(Product).delete()

        products = [
            Product(
                title=str(row["title"]),
                price=float(row["price"]),
                availability=str(row["availability"]),
                rating=int(row["rating"]),
                product_url=str(row["product_url"]),
                scraped_at=scraped_at,
            )
            for _, row in df.iterrows()
        ]

        session.add_all(products)
        session.commit()

    return len(df)


def import_clean_csv_to_db(clean_file: Path = CLEAN_DATA_FILE) -> int:
    """Load cleaned CSV data and save it to the products table."""
    df = load_clean_data(clean_file)
    return save_products_to_db(df)


def read_products() -> pd.DataFrame:
    """Return all products from SQLite as a pandas DataFrame."""
    create_tables()
    engine = get_engine()
    query = "SELECT title, price, availability, rating, product_url, scraped_at FROM products"
    return pd.read_sql(query, engine)


def main() -> None:
    """Run CSV-to-database import from the command line."""
    inserted_count = import_clean_csv_to_db()
    print(f"Saved {inserted_count} products to {DATABASE_FILE}")


if __name__ == "__main__":
    main()
