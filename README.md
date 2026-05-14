# Automated Competitor Product Price Monitoring Dashboard

A beginner-friendly, production-like Python project that scrapes product data from [Books to Scrape](https://books.toscrape.com/), cleans it, stores it in SQLite, and displays insights in a Streamlit dashboard.

## Business Problem

Businesses often need to monitor competitor pricing and product availability. Manually checking competitor websites is slow and error-prone. This project automates the collection, cleaning, storage, and visualization of public product data so teams can make faster market intelligence decisions.

## Project Overview

The pipeline performs four main jobs:

1. Scrape book titles, prices, availability, ratings, and product URLs across paginated pages.
2. Clean the raw data by standardizing prices, removing duplicates, and handling missing values.
3. Store the cleaned data in a SQLite database using SQLAlchemy.
4. Display searchable metrics, tables, and charts in a Streamlit dashboard.

## Architecture

```text
books.toscrape.com
        |
        |
        v
scraper/scrape.py
        |
        v
data/raw/books_raw.csv
        |
        v
scraper/clean.py
        |
        v
data/processed/books_cleaned.csv
        |
        v
database/db.py
        |
        v
database/products.db
        |
        v
app/dashboard.py
```

## Folder Structure

```text
.
+-- app/
|   `-- dashboard.py
+-- data/
|   +-- processed/
|   `-- raw/
+-- database/
|   `-- db.py
+-- logs/
+-- scraper/
|   +-- clean.py
|   `-- scrape.py
+-- scheduler.py
+-- requirements.txt
+-- README.md
`-- .gitignore
```

## Technologies Used

- Python for the full pipeline
- requests for downloading web pages
- BeautifulSoup4 for HTML parsing
- pandas for data cleaning and analysis
- SQLAlchemy for database modeling and SQLite access
- SQLite for local storage
- Streamlit for the dashboard
- APScheduler for automated 24-hour pipeline runs

## Setup Instructions

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```bash
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Commands to Run

Run the project in this order from the project root:

```bash
python scraper/scrape.py
python scraper/clean.py
python database/db.py
streamlit run app/dashboard.py
```

Open the local Streamlit URL shown in your terminal, usually:

```text
http://localhost:8501
```

## Automation

The scheduler runs the complete pipeline immediately, then repeats it every 24 hours:

```bash
python scheduler.py
```

Pipeline order:

1. Scrape product data from Books to Scrape.
2. Save raw data to `data/raw/books_raw.csv`.
3. Clean and standardize the raw data.
4. Save cleaned data to `data/processed/books_cleaned.csv`.
5. Replace the latest product snapshot in `database/products.db`.

Keep `scheduler.py` running on a server, VM, or local machine if you want automated updates.

## Dashboard Features

- Search products by title
- Filter by availability
- Filter by price range
- View total product count
- View average price
- View availability metrics
- Explore product table with clickable product URLs
- View price distribution and availability charts

## Deployment Instructions

### Streamlit Cloud

1. Push this project to a GitHub repository.
2. Go to [Streamlit Cloud](https://streamlit.io/cloud).
3. Create a new app and connect your GitHub repository.
4. Set the main file path to:

```text
app/dashboard.py
```

5. Make sure `requirements.txt` is committed.
6. Deploy the app.

Important: Streamlit Cloud hosts the dashboard, but it is not designed for always-on background schedulers. For scheduled scraping, run `python scheduler.py` on a separate always-on machine or use a service such as GitHub Actions, cron on a server, or a cloud VM.

For a simple Streamlit Cloud demo, run the pipeline locally first, commit the generated SQLite database only if your assignment permits generated data in the repository, and then deploy the dashboard.

## Future Improvements

- Add price history instead of replacing the latest snapshot.
- Add email alerts for large price changes.
- Add more competitor websites.
- Add proxy and retry support for larger scraping workloads.
- Add tests for scraper, cleaner, and database functions.
- Add a cloud database such as PostgreSQL for production deployments.

## Notes

This project scrapes a public demo website made for practicing web scraping. For real competitor websites, always review the website terms of service and `robots.txt`, and use respectful request rates.
