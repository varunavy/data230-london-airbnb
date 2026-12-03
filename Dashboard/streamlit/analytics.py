"""Descriptive summaries only. No model fitting or simulated predictions."""
from pathlib import Path
import numpy as np
import pandas as pd

BLUE = "#315D87"
TEAL = "#167C80"
ORANGE = "#B87426"


def load_listings(path):
    df = pd.read_csv(path, dtype={"id": "string"})
    required = {"id", "top_rating", "neighbourhood_cleansed", "room_type",
                "calculated_host_listings_count", "number_of_reviews", "n_amenities",
                "minimum_nights_c", "availability_365", "observed_price_gbp"}
    missing = required - set(df)
    if missing:
        raise ValueError("Missing dashboard columns: " + ", ".join(sorted(missing)))
    if not df.id.is_unique or df.id.isna().any():
        raise ValueError("Listing IDs must be present and unique.")
    if not df.top_rating.isin([0, 1]).all():
        raise ValueError("top_rating must be a complete binary target.")
    count = df.calculated_host_listings_count
    df["Portfolio"] = np.select([count.eq(1), count.between(2, 5), count.ge(6)],
                                ["1 listing", "2–5 listings", "6+ listings"], default="Unknown")
    df["Borough"] = df.neighbourhood_cleansed
    df["Room type"] = df.room_type
    return df


def filter_listings(df, boroughs, room_types, portfolios, minimum_reviews):
    return df.loc[df.Borough.isin(boroughs) & df["Room type"].isin(room_types)
                  & df.Portfolio.isin(portfolios)
                  & df.number_of_reviews.ge(minimum_reviews)].copy()


def summarize(df, group):
    """Wilson intervals describe listing-level sampling uncertainty, not causality."""
    result = df.groupby(group, observed=True, sort=False).agg(
        listings=("id", "size"), top=("top_rating", "sum"),
        median_price=("observed_price_gbp", "median"),
        observed_prices=("observed_price_gbp", "count")).reset_index()
    n = result.listings.to_numpy(dtype=float)
    p = result.top.to_numpy(dtype=float) / n
    z = 1.96
    den = 1 + z*z/n
    center = (p + z*z/(2*n)) / den
    half = z * np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    result["rate"] = 100*p
    result["low"] = 100*(center-half)
    result["high"] = 100*(center+half)
    result["price_coverage"] = 100*result.observed_prices/result.listings
    return result


def pattern_data(df, feature):
    out = df.copy()
    definitions = {
        "Amenities listed": ("n_amenities", [-1, 19, 39, 59, np.inf],
                             ["0–19", "20–39", "40–59", "60+"]),
        "Minimum stay": ("minimum_nights_c", [0, 1, 3, 6, 29, np.inf],
                         ["1 night", "2–3 nights", "4–6 nights", "7–29 nights", "30+ nights"]),
        "Days available": ("availability_365", [-1, 90, 180, 270, 365],
                           ["0–90 days", "91–180 days", "181–270 days", "271–365 days"]),
        "Review count": ("number_of_reviews", [0, 4, 24, np.inf],
                         ["1–4 reviews", "5–24 reviews", "25+ reviews"]),
    }
    if feature == "Host portfolio":
        out["Group"] = pd.Categorical(out.Portfolio,
                                      categories=["1 listing", "2–5 listings", "6+ listings"], ordered=True)
    else:
        column, edges, labels = definitions[feature]
        out["Group"] = pd.cut(out[column], edges, labels=labels)
    return summarize(out, "Group").sort_values("Group")


def default_data_path():
    return Path(__file__).resolve().parent / "data" / "dashboard_listings.csv.gz"
