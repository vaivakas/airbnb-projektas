"""Iš neapdorotų failų padaro dvi tvarkingas lenteles.

data/processed/listings.csv         viena eilutė = vienas skelbimas
data/processed/reviews_monthly.csv  viena eilutė = vienas miestas ir mėnuo

Paleidimas:  python src/prepare.py
"""

import html
import json

import numpy as np
import pandas as pd
from matplotlib.path import Path as Shape

from cleaning import currency, fix_encoding, is_suspicious_price, parse_bathrooms, parse_price
from download import CITIES, PROJECT, data_date, raw_dir

PROCESSED = PROJECT / "data" / "processed"
LONG_STAY = 28  # pasirinkta ilgos viešnagės riba


def read_listings(city):
    """Perskaito vieno miesto skelbimus ir prideda stulpelį city."""
    raw = pd.read_csv(raw_dir(city) / "listings.csv.gz", low_memory=False)
    raw["city"] = city
    return raw


def read_reviews(city):
    """Perskaito vieno miesto atsiliepimų datas."""
    path = raw_dir(city) / "reviews.csv"
    reviews = pd.read_csv(path, parse_dates=["date"])
    reviews["city"] = city
    return reviews


def is_inside_city(city, longitude, latitude):
    """Kiekvienam taškui pasako, ar jis patenka į kurį nors miesto rajoną."""
    path = raw_dir(city) / "neighbourhoods.geojson"
    areas = json.loads(path.read_text(encoding="utf-8"))["features"]
    points = np.column_stack([longitude, latitude])
    inside = np.zeros(len(points), dtype=bool)
    for area in areas:
        shape = area["geometry"]
        parts = shape["coordinates"]
        if shape["type"] == "Polygon":
            parts = [parts]
        for outline, *holes in parts:
            in_part = Shape(outline).contains_points(points)
            for hole in holes:
                in_part &= ~Shape(hole).contains_points(points)
            inside |= in_part
    return inside


def is_broken_name(name):
    """Pasako, ar pavadinime liko HTML kodo arba neperskaitomas ženklas."""
    if not isinstance(name, str):
        return False
    return html.unescape(name) != name or "<br" in name or "\ufffd" in name


def tidy_listings(raw, city):
    """Palieka tik reikalingus stulpelius ir prideda įspėjimo žymas.

    Nė viena eilutė neištrinama. Savininkų duomenys, pavadinimai ir
    aprašymai į tvarkingą lentelę nepatenka.
    """
    required = ["id", "price", "latitude", "longitude", "price_quote_raw",
                "price_quote_checkin_date", "price_quote_checkout_date",
                "price_quote_price_per_night", "neighbourhood_cleansed"]
    missing = sorted(set(required) - set(raw.columns))
    if missing:
        raise ValueError(f"{city} – trūksta analizei būtinų stulpelių {missing}")

    # Jei šaltinyje nėra papildomo stulpelio, paliekame tuščias reikšmes.
    optional = ["name", "room_type", "accommodates", "bedrooms", "bathrooms_text",
                "number_of_reviews", "review_scores_rating"]
    raw = raw.reindex(columns=required + optional + ["city"])
    check_in = pd.to_datetime(raw["price_quote_checkin_date"], errors="coerce")
    check_out = pd.to_datetime(raw["price_quote_checkout_date"], errors="coerce")
    price = raw["price"].map(parse_price).astype(float)
    unit = raw["price_quote_raw"].map(currency)
    nightly = pd.to_numeric(raw["price_quote_price_per_night"], errors="coerce")
    verified = (unit == "EUR") & (price == nightly)

    tidy = pd.DataFrame({
        "city": raw["city"],
        "data_date": data_date(city),
        "listing_id": raw["id"],
        "neighbourhood": raw["neighbourhood_cleansed"].map(fix_encoding),
        "latitude": raw["latitude"],
        "longitude": raw["longitude"],
        "room_type": raw["room_type"],
        "accommodates": raw["accommodates"],
        "bedrooms": raw["bedrooms"],
        "bathrooms": raw["bathrooms_text"].map(parse_bathrooms).astype(float),
        "price_raw": price,
        "currency": unit,
        "price_eur": price.where(verified),
        "quote_nights": (check_out - check_in).dt.days,
        "n_reviews": raw["number_of_reviews"],
        "rating": raw["review_scores_rating"],
    })

    # Žymos: True reiškia „atsargiai su šia eilute“.
    tidy["price_suspicious"] = tidy["price_raw"].map(is_suspicious_price).astype(bool)
    tidy["price_long_stay"] = tidy["quote_nights"] >= LONG_STAY
    tidy["rating_one_review"] = (tidy["rating"] == 5) & (tidy["n_reviews"] == 1)
    tidy["outside_city"] = ~is_inside_city(city, tidy["longitude"], tidy["latitude"])
    tidy["name_broken"] = raw["name"].map(is_broken_name).astype(bool)
    tidy["neighbourhood_fixed"] = raw["neighbourhood_cleansed"].notna() & (tidy["neighbourhood"] != raw["neighbourhood_cleansed"])
    return tidy


def join_reviews(reviews, listings):
    """Prie atsiliepimų prijungia skelbimus. Stulpelis _merge rodo, kas nesusijungė."""
    keys = ["city", "listing_id"]
    return reviews.merge(
        listings[keys + ["room_type"]],
        on=keys,
        how="outer",
        validate="many_to_one",
        indicator=True,
    )


def count_by_month(joined):
    """Suskaičiuoja kiekvieno miesto atsiliepimus pagal mėnesį."""
    matched = joined[joined["_merge"] == "both"]
    monthly = matched.groupby("city").resample("MS", on="date").size()
    return monthly.rename("n_reviews").reset_index().rename(columns={"date": "month"})


def main():
    listings = pd.concat(
        [tidy_listings(read_listings(city), city) for city in CITIES],
        ignore_index=True,
    )
    reviews = pd.concat([read_reviews(city) for city in CITIES], ignore_index=True)
    joined = join_reviews(reviews, listings)
    monthly = count_by_month(joined)

    if monthly["n_reviews"].sum() != (joined["_merge"] == "both").sum():
        raise ValueError("Mėnesių suvestinėje nesutampa atsiliepimų skaičius.")

    PROCESSED.mkdir(parents=True, exist_ok=True)
    listings.to_csv(PROCESSED / "listings.csv", index=False)
    monthly.to_csv(PROCESSED / "reviews_monthly.csv", index=False)

    print(f"Skelbimų: {len(listings)}, atsiliepimų: {len(reviews)}")
    print(f"Skelbimai be atsiliepimų: {(joined['_merge'] == 'right_only').sum()}")
    print(f"Atsiliepimai be skelbimo: {(joined['_merge'] == 'left_only').sum()}")


if __name__ == "__main__":
    main()
