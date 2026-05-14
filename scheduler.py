"""
Run the full scrape -> clean -> database pipeline automatically every 24 hours.

Keep this process running on a server, VM, or local machine when you want
scheduled updates. Streamlit Cloud can host the dashboard, but it does not run
always-on background schedulers.
"""

from __future__ import annotations

import logging
import time
from pathlib import Path

from apscheduler.schedulers.blocking import BlockingScheduler

from database.db import import_clean_csv_to_db
from scraper.clean import clean_data
from scraper.scrape import save_raw_data, scrape_books


PROJECT_ROOT = Path(__file__).resolve().parent
LOG_FILE = PROJECT_ROOT / "logs" / "scheduler.log"


def configure_logging() -> None:
    """Configure scheduler logs."""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(LOG_FILE, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def run_pipeline() -> None:
    """Run the complete data pipeline once."""
    logging.info("Starting pipeline run.")
    books = scrape_books()
    save_raw_data(books)
    clean_data()
    inserted_count = import_clean_csv_to_db()
    logging.info("Pipeline finished. Saved %s products to the database.", inserted_count)


def main() -> None:
    """Start the scheduler and run the pipeline every 24 hours."""
    configure_logging()

    scheduler = BlockingScheduler()
    scheduler.add_job(run_pipeline, "interval", hours=24, id="daily_product_price_pipeline")

    logging.info("Running initial pipeline immediately.")
    run_pipeline()

    logging.info("Scheduler started. Next runs will happen every 24 hours.")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logging.info("Scheduler stopped.")
        time.sleep(1)


if __name__ == "__main__":
    main()
