"""
Scrape product data from https://books.toscrape.com/.

This file is intentionally beginner-friendly: each step is split into small
functions, errors are handled gracefully, and the raw output is saved as CSV.
"""

from __future__ import annotations

import csv
import logging
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_FILE = PROJECT_ROOT / "data" / "raw" / "books_raw.csv"
LOG_FILE = PROJECT_ROOT / "logs" / "scraper.log"

BASE_URL = "https://books.toscrape.com/"
START_URL = urljoin(BASE_URL, "catalogue/page-1.html")
REQUEST_TIMEOUT_SECONDS = 15
REQUEST_DELAY_SECONDS = 0.5

CSV_COLUMNS = ["title", "price", "availability", "rating", "product_url"]


def configure_logging() -> None:
    """Write scraper progress and errors to both the terminal and a log file."""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def fetch_page(url: str) -> BeautifulSoup | None:
    """Download one page and return a BeautifulSoup object.

    Returning None lets the scraper continue or stop cleanly if a page fails.
    """
    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
        response.raise_for_status()
        response.encoding = "utf-8"
        return BeautifulSoup(response.text, "html.parser")
    except requests.RequestException as error:
        logging.error("Could not fetch %s: %s", url, error)
        return None


def clean_text(value: str | None, default: str = "Not available") -> str:
    """Normalize spaces and provide a safe fallback for missing values."""
    if not value:
        return default
    return " ".join(value.strip().split())


def extract_rating(book_card: BeautifulSoup) -> str:
    """Extract rating from CSS classes such as 'star-rating Three'."""
    rating_tag = book_card.select_one("p.star-rating")
    if not rating_tag:
        return "Not available"

    classes = rating_tag.get("class", [])
    for class_name in classes:
        if class_name != "star-rating":
            return class_name

    return "Not available"


def extract_book(book_card: BeautifulSoup) -> dict[str, str]:
    """Extract product fields from one book card."""
    title_tag = book_card.select_one("h3 a")
    price_tag = book_card.select_one(".price_color")
    availability_tag = book_card.select_one(".availability")

    title = clean_text(title_tag.get("title") if title_tag else None)
    price = clean_text(price_tag.get_text() if price_tag else None)
    availability = clean_text(availability_tag.get_text() if availability_tag else None)

    product_url = "Not available"
    if title_tag and title_tag.get("href"):
        product_url = urljoin(BASE_URL, "catalogue/" + title_tag["href"])

    return {
        "title": title,
        "price": price,
        "availability": availability,
        "rating": extract_rating(book_card),
        "product_url": product_url,
    }


def find_next_page(soup: BeautifulSoup, current_url: str) -> str | None:
    """Find the next pagination URL, or return None on the final page."""
    next_link = soup.select_one("li.next a")
    if not next_link or not next_link.get("href"):
        return None
    return urljoin(current_url, next_link["href"])


def scrape_books() -> list[dict[str, str]]:
    """Scrape all paginated listing pages from Books to Scrape."""
    books: list[dict[str, str]] = []
    current_url: str | None = START_URL
    page_number = 1

    while current_url:
        logging.info("Scraping page %s: %s", page_number, current_url)
        soup = fetch_page(current_url)
        if soup is None:
            logging.warning("Stopping scraper because page %s failed.", page_number)
            break

        book_cards = soup.select("article.product_pod")
        if not book_cards:
            logging.warning("No product cards found on %s", current_url)

        for book_card in book_cards:
            try:
                books.append(extract_book(book_card))
            except Exception as error:  # Keeps one bad product from stopping the run.
                logging.exception("Could not parse one product card: %s", error)

        current_url = find_next_page(soup, current_url)
        page_number += 1
        time.sleep(REQUEST_DELAY_SECONDS)

    logging.info("Scraped %s products.", len(books))
    return books


def save_raw_data(rows: list[dict[str, str]], output_file: Path = RAW_DATA_FILE) -> None:
    """Save raw scraped rows to CSV."""
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with output_file.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    logging.info("Raw CSV saved to %s", output_file)


def main() -> None:
    """Run the scraper as a standalone script."""
    configure_logging()
    books = scrape_books()
    save_raw_data(books)


if __name__ == "__main__":
    main()
