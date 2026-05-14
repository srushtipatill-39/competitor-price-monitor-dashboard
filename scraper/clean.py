"""
Clean raw scraped data and save a separate cleaned CSV file.

The raw scraper output keeps website text as-is. This cleaner standardizes the
columns so the dashboard and database can work with reliable values.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_FILE = PROJECT_ROOT / "data" / "raw" / "books_raw.csv"
CLEAN_DATA_FILE = PROJECT_ROOT / "data" / "processed" / "books_cleaned.csv"
LOG_FILE = PROJECT_ROOT / "logs" / "cleaner.log"

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


def configure_logging() -> None:
    """Write cleaner progress and errors to a log file and the terminal."""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def clean_price(price: object) -> float | None:
    """Convert a price like 'GBP 51.77' into a numeric value like 51.77."""
    if pd.isna(price):
        return None

    match = re.search(r"\d+(\.\d+)?", str(price))
    if not match:
        return None

    return float(match.group())


def clean_availability(availability: object) -> str:
    """Standardize availability text into simple dashboard-friendly labels."""
    if pd.isna(availability):
        return "Unknown"

    text = " ".join(str(availability).split())
    if "in stock" in text.lower():
        return "In stock"
    if "out of stock" in text.lower():
        return "Out of stock"
    return text or "Unknown"


def clean_data(raw_file: Path = RAW_DATA_FILE, clean_file: Path = CLEAN_DATA_FILE) -> pd.DataFrame:
    """Load raw CSV, clean the records, and write the cleaned CSV."""
    if not raw_file.exists():
        raise FileNotFoundError(
            f"Raw data file not found: {raw_file}. Run `python scraper/scrape.py` first."
        )

    df = pd.read_csv(raw_file)
    logging.info("Loaded %s raw rows.", len(df))

    expected_columns = ["title", "price", "availability", "rating", "product_url"]
    for column in expected_columns:
        if column not in df.columns:
            df[column] = None

    df["title"] = df["title"].fillna("Unknown title").astype(str).str.strip()
    df["product_url"] = df["product_url"].fillna("Not available").astype(str).str.strip()
    df["price"] = df["price"].apply(clean_price)
    df["availability"] = df["availability"].apply(clean_availability)
    df["rating"] = df["rating"].map(RATING_MAP).fillna(0).astype(int)

    df = df.drop_duplicates(subset=["title", "product_url"])
    df = df.dropna(subset=["price"])
    df = df.sort_values(["title", "price"]).reset_index(drop=True)

    clean_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(clean_file, index=False, encoding="utf-8")
    logging.info("Saved %s cleaned rows to %s", len(df), clean_file)

    return df


def main() -> None:
    """Run the cleaner as a standalone script."""
    configure_logging()
    clean_data()


if __name__ == "__main__":
    main()
