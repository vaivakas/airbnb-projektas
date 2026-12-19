"""Atsisiunčia Inside Airbnb duomenis į data/raw/<miestas>/<data>/.

Paleidimas iš projekto aplanko:  python src/download.py
Duomenų šaltinis: https://insideairbnb.com (CC BY 4.0)
"""

from pathlib import Path

import requests

# Projekto aplankas: šis failas yra src/ viduje, todėl lipam du laiptelius aukštyn.
PROJECT = Path(__file__).resolve().parent.parent
RAW = PROJECT / "data" / "raw"

BASE_URL = "https://data.insideairbnb.com"

# Miestas, duomenų kelias, pavadinimas, vietininkas ir spalva (Okabe–Ito).
# Lyginame tik miestus, kurių pasiūlymai teikiami eurais.
CITIES = {
    "Riga": ("latvia/riga/riga/2026-09-25", "Ryga", "Rygoje", "#0072B2"),
    "Lisbon": ("portugal/lisbon/lisbon/2026-09-19", "Lisabona", "Lisabonoje", "#E69F00"),
    "Athens": ("greece/attica/athens/2026-09-22", "Atėnai", "Atėnuose", "#56B4E9"),
    "Vienna": ("austria/vienna/vienna/2026-09-17", "Viena", "Vienoje", "#009E73"),
    "Barcelona": ("spain/catalonia/barcelona/2026-09-17", "Barselona", "Barselonoje", "#D55E00"),
}


def data_date(city):
    """Data yra paskutinė šaltinio kelio dalis."""
    return CITIES[city][0].split("/")[-1]


def raw_dir(city):
    """Kiekvienai duomenų versijai skirtas atskiras aplankas."""
    return RAW / city.lower() / data_date(city)


# Šių trijų failų reikia kiekvienam miestui.
FILES = [
    "data/listings.csv.gz",
    "visualisations/reviews.csv",
    "visualisations/neighbourhoods.geojson",
]


def download_file(url, target):
    """Atsisiunčia vieną failą. Jei jis jau yra, nieko nedaro."""
    if target.exists():
        print(f"  jau yra:    {target.name}")
        return

    target.parent.mkdir(parents=True, exist_ok=True)

    # Pirma rašom į laikiną failą. Jei dings internetas, neliks pusės failo,
    # kuris atrodytų kaip geras.
    temporary = target.with_name(target.name + ".part")
    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()  # sustoja, jei nuoroda neveikia
        with open(temporary, "wb") as file:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                file.write(chunk)
    temporary.replace(target)
    print(f"  atsisiųsta: {target.name}")


def main():
    for city, (path, name_lt, where, color) in CITIES.items():
        print(name_lt)
        for name in FILES:
            url = f"{BASE_URL}/{path}/{name}"
            target = raw_dir(city) / Path(name).name
            download_file(url, target)


if __name__ == "__main__":
    main()
