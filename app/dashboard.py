"""
Streamlit dashboard for competitor product price monitoring.

Run with:
    streamlit run app/dashboard.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database.db import DATABASE_FILE, read_products


st.set_page_config(
    page_title="Competitor Price Monitoring Dashboard",
    page_icon=":bar_chart:",
    layout="wide",
)


@st.cache_data(ttl=300)
def load_products() -> pd.DataFrame:
    """Load products from SQLite and cache briefly for a faster dashboard."""
    return read_products()


def show_empty_state() -> None:
    """Guide users when the database has not been created yet."""
    st.title("Automated Competitor Product Price Monitoring Dashboard")
    st.warning("No product data found yet.")
    st.write("Run these commands from the project root:")
    st.code(
        "python scraper/scrape.py\n"
        "python scraper/clean.py\n"
        "python database/db.py\n"
        "streamlit run app/dashboard.py",
        language="bash",
    )


def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Add sidebar filters and return the filtered DataFrame."""
    st.sidebar.header("Filters")

    search_text = st.sidebar.text_input("Search title")
    availability_options = sorted(df["availability"].dropna().unique())
    selected_availability = st.sidebar.multiselect(
        "Availability",
        options=availability_options,
        default=availability_options,
    )

    min_price = float(df["price"].min())
    max_price = float(df["price"].max())
    selected_price = st.sidebar.slider(
        "Price range",
        min_value=min_price,
        max_value=max_price,
        value=(min_price, max_price),
    )

    filtered = df.copy()
    if search_text:
        filtered = filtered[filtered["title"].str.contains(search_text, case=False, na=False)]

    if selected_availability:
        filtered = filtered[filtered["availability"].isin(selected_availability)]

    filtered = filtered[
        (filtered["price"] >= selected_price[0]) & (filtered["price"] <= selected_price[1])
    ]
    return filtered


def main() -> None:
    """Render the Streamlit dashboard."""
    st.title("Automated Competitor Product Price Monitoring Dashboard")
    st.caption("Market intelligence from publicly available product listings")

    if not Path(DATABASE_FILE).exists():
        show_empty_state()
        return

    df = load_products()
    if df.empty:
        show_empty_state()
        return

    filtered_df = apply_filters(df)

    total_products = len(filtered_df)
    average_price = filtered_df["price"].mean() if total_products else 0
    in_stock_count = int((filtered_df["availability"] == "In stock").sum())
    out_of_stock_count = int((filtered_df["availability"] == "Out of stock").sum())

    metric_1, metric_2, metric_3, metric_4 = st.columns(4)
    metric_1.metric("Total Products", f"{total_products:,}")
    metric_2.metric("Average Price", f"GBP {average_price:,.2f}")
    metric_3.metric("In Stock", f"{in_stock_count:,}")
    metric_4.metric("Out of Stock", f"{out_of_stock_count:,}")

    st.subheader("Product Table")
    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "price": st.column_config.NumberColumn("Price", format="GBP %.2f"),
            "rating": st.column_config.NumberColumn("Rating", format="%d / 5"),
            "product_url": st.column_config.LinkColumn("Product URL"),
        },
    )

    st.subheader("Price Distribution")
    st.bar_chart(filtered_df["price"].value_counts(bins=10).sort_index())

    st.subheader("Availability Statistics")
    availability_counts = filtered_df["availability"].value_counts()
    st.bar_chart(availability_counts)

    latest_scrape = pd.to_datetime(df["scraped_at"]).max()
    st.caption(f"Latest database update: {latest_scrape}")


if __name__ == "__main__":
    main()
