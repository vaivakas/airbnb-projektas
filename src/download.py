"""Atsisiunčia Inside Airbnb duomenis į data/raw/<miestas>/.

Paleidimas iš projekto aplanko:  python src/download.py
Duomenų šaltinis: https://insideairbnb.com (CC BY 4.0)
"""

from pathlib import Path

import requests

# Projekto aplankas: šis failas yra src/ viduje, todėl lipam du laiptelius aukštyn.
PROJECT = Path(__file__).resolve().parent.parent
RAW = PROJECT / "data" / "raw"

BASE_URL = "https://data.insideairbnb.com"

# Naujas miestas = viena nauja eilutė. Data yra duomenų rinkinio data.
CITIES = {
    "Riga": "latvia/riga/riga/2026-09-25",
    "Lisbon": "portugal/lisbon/lisbon/2026-09-19",
    "Athens": "greece/attica/athens/2026-09-22",
    "Vienna": "austria/vienna/vienna/2026-09-17",
    "Barcelona": "spain/catalonia/barcelona/2026-09-17",
}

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
    for city, path in CITIES.items():
        print(city)
        for name in FILES:
            url = f"{BASE_URL}/{path}/{name}"
            target = RAW / city.lower() / Path(name).name
            download_file(url, target)


if __name__ == "__main__":
    main()
