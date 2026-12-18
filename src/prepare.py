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

from cleaning import fix_encoding, is_suspicious_price, parse_bathrooms, parse_price
from download import CITIES, PROJECT, RAW

PROCESSED = PROJECT / "data" / "processed"
LONG_STAY = 28  # nuo tiek naktų kaina laikoma mėnesio nuomos kaina


def read_listings(city):
    """Perskaito vieno miesto skelbimus ir prideda stulpelį city."""
    raw = pd.read_csv(RAW / city.lower() / "listings.csv.gz", low_memory=False)
    raw["city"] = city
    return raw


def read_reviews(city):
    """Perskaito vieno miesto atsiliepimų datas."""
    path = RAW / city.lower() / "reviews.csv"
    reviews = pd.read_csv(path, parse_dates=["date"])
    reviews["city"] = city
    return reviews


def is_inside_city(city, longitude, latitude):
    """Kiekvienam taškui pasako, ar jis patenka į kurį nors miesto rajoną."""
    path = RAW / city.lower() / "neighbourhoods.geojson"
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
    check_in = pd.to_datetime(raw["price_quote_checkin_date"])
    check_out = pd.to_datetime(raw["price_quote_checkout_date"])

    tidy = pd.DataFrame({
        "city": raw["city"],
        "data_date": CITIES[city].split("/")[-1],
        "listing_id": raw["id"],
        "neighbourhood": raw["neighbourhood_cleansed"].map(fix_encoding),
        "latitude": raw["latitude"],
        "longitude": raw["longitude"],
        "room_type": raw["room_type"],
        "accommodates": raw["accommodates"],
        "bedrooms": raw["bedrooms"],
        "bathrooms": raw["bathrooms_text"].map(parse_bathrooms).astype(float),
        "price_eur": raw["price"].map(parse_price).astype(float),
        "quote_nights": (check_out - check_in).dt.days,
        "n_reviews": raw["number_of_reviews"],
        "rating": raw["review_scores_rating"],
    })

    # Žymos: True reiškia „atsargiai su šia eilute“.
    tidy["price_suspicious"] = tidy["price_eur"].map(is_suspicious_price).astype(bool)
    tidy["price_long_stay"] = tidy["quote_nights"] >= LONG_STAY
    tidy["rating_one_review"] = (tidy["rating"] == 5) & (tidy["n_reviews"] == 1)
    tidy["outside_city"] = ~is_inside_city(city, tidy["longitude"], tidy["latitude"])
    tidy["name_broken"] = raw["name"].map(is_broken_name).astype(bool)
    tidy["neighbourhood_fixed"] = tidy["neighbourhood"] != raw["neighbourhood_cleansed"]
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

    PROCESSED.mkdir(parents=True, exist_ok=True)
    listings.to_csv(PROCESSED / "listings.csv", index=False)
    monthly.to_csv(PROCESSED / "reviews_monthly.csv", index=False)

    print(f"Skelbimų: {len(listings)}, atsiliepimų: {len(reviews)}")
    print(f"Skelbimai be atsiliepimų: {(joined['_merge'] == 'right_only').sum()}")
    print(f"Atsiliepimai be skelbimo: {(joined['_merge'] == 'left_only').sum()}")


if __name__ == "__main__":
    main()
