"""Nupiešia visus galutinius paveikslus į figures/.

Skaito tik sutvarkytas lenteles iš data/processed/.
Skaičiai pavadinimuose apskaičiuojami iš duomenų.

Paleidimas:  python src/figures.py
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

from download import PROJECT
from prepare import PROCESSED

FIGURES = PROJECT / "figures"
MM = 1 / 25.4  # milimetrai coliais

# Stilius visiems paveikslams aprašytas tik čia.
STYLE = {
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.constrained_layout.use": True,
    "savefig.dpi": 200,
    "pdf.fonttype": 42,
}
ARTICLE = {"font.size": 7, "axes.titlesize": 7, "lines.linewidth": 1}
SLIDE = {"font.size": 20, "axes.titlesize": 26, "lines.linewidth": 4}

# Okabe–Ito spalvos: jas skiria ir spalvų neskiriantys žmonės.
COLORS = {
    "Riga": "#0072B2",
    "Lisbon": "#E69F00",
    "Athens": "#56B4E9",
    "Vienna": "#009E73",
    "Barcelona": "#D55E00",
}
NAMES = {"Riga": "Ryga", "Lisbon": "Lisabona", "Athens": "Atėnai",
         "Vienna": "Viena", "Barcelona": "Barselona"}
WHERE = {"Riga": "Rygoje", "Lisbon": "Lisabonoje", "Athens": "Atėnuose",
         "Vienna": "Vienoje", "Barcelona": "Barselonoje"}
MONTHS = ["Sau", "Vas", "Kov", "Bal", "Geg", "Bir",
          "Lie", "Rgp", "Rgs", "Spa", "Lap", "Grd"]


def number(value, digits=1):
    """Skaičius su lietuvišku kableliu.

    >>> number(3.54)
    '3,5'
    >>> number(71.0, 0)
    '71'
    """
    return f"{value:.{digits}f}".replace(".", ",")


def comparable_prices(listings):
    """Palieka tik palygintinas kainas: žinomas, neįtartinas, trumpoms viešnagėms."""
    good = listings["price_eur"].notna()
    good &= ~listings["price_suspicious"] & ~listings["price_long_stay"]
    return listings[good]


def season_index(monthly, years=(2023, 2025)):
    """Atsiliepimai pagal mėnesį, kai vidutinis tų metų mėnuo = 100."""
    table = monthly[monthly["month"].dt.year.between(*years)].copy()
    table["year"] = table["month"].dt.year
    mean = table.groupby(["city", "year"])["n_reviews"].transform("mean")
    table["index"] = table["n_reviews"] / mean * 100
    return table.groupby([table["month"].dt.month, "city"])["index"].mean().unstack()


def plot_prices(listings):
    """Pasiskirstymas: kainos miestuose (dėžutės ir taškai, logaritminė skalė)."""
    prices = comparable_prices(listings)
    medians = prices.groupby("city")["price_eur"].median().sort_values()
    low, high = medians.index[0], medians.index[-1]
    random = np.random.default_rng(1)

    fig, ax = plt.subplots(figsize=(183 * MM, 95 * MM))
    for row, city in enumerate(medians.index):
        values = prices.loc[prices["city"] == city, "price_eur"]
        sample = values.sample(min(800, len(values)), random_state=1)
        ax.scatter(sample, row + random.uniform(-0.32, 0.32, len(sample)),
                   s=4, color=COLORS[city], alpha=0.35, linewidths=0)
        ax.boxplot(values, positions=[row], orientation="horizontal", widths=0.4,
                   whis=(5, 95), showfliers=False,
                   medianprops={"color": "black", "linewidth": 2})
        ax.text(medians[city], row + 0.36, f"{number(medians[city], 0)} €",
                ha="center", va="bottom", fontweight="bold")
    ax.set_xscale("log")
    ax.set_xlim(20, 1500)
    ax.xaxis.set_major_locator(FixedLocator([25, 50, 100, 200, 400, 800]))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.0f}"))
    ax.set_yticks(range(len(medians)), [NAMES[city] for city in medians.index])
    ax.set_ylim(-0.6, len(medians) - 0.25)
    ax.set_xlabel("Kaina už naktį (€, logaritminė skalė)\n"
                  "Dėžutė – vidurinė pusė skelbimų, ūsai – 5–95 %, taškai – iki 800 atsitiktinių skelbimų")
    ratio = number(medians[high] / medians[low])
    ax.set_title(f"{WHERE[high]} įprasta nakties kaina {ratio} karto didesnė nei {WHERE[low]}")
    fig.savefig(FIGURES / "1_kainos.png")
    plt.close(fig)


def draw_seasons(ax, season, label_gap):
    """Nubraižo sezoniškumo linijas ir užrašo miestų vardus prie jų galų."""
    ax.axhline(100, color="0.75", linewidth=1, zorder=0)
    for city in season:
        ax.plot(season.index, season[city], color=COLORS[city])
    # Užrašai išstumdomi, kad neliptų vienas ant kito.
    position = -np.inf
    for city, value in season.iloc[-1].sort_values().items():
        position = max(value, position + label_gap)
        ax.text(12.2, position, NAMES[city], color=COLORS[city], va="center", fontweight="bold")
    ax.set_xticks(range(1, 13), MONTHS)
    ax.set_xlim(1, 12)
    ax.set_ylim(0, None)
    ax.set_ylabel("Atsiliepimai (vidutinis mėnuo = 100)")


def plot_seasons(monthly):
    """Laikas: sezoniškumas. Dvi versijos: straipsniui (PDF) ir skaidrei (PNG)."""
    season = season_index(monthly)
    swing = season.max() / season.min()
    most, least = swing.idxmax(), swing.idxmin()
    first = f"{WHERE[most]} judriausias mėnuo {number(swing[most])} karto judresnis už ramiausią,"
    second = f"{WHERE[least]} – tik {number(swing[least])} karto"

    with plt.rc_context(ARTICLE):
        fig, ax = plt.subplots(figsize=(89 * MM, 65 * MM))
        draw_seasons(ax, season, label_gap=9)
        ax.set_xticks(range(1, 13), [month[0] for month in MONTHS])
        ax.set_xlabel("Mėnuo (2023–2025 m. vidurkis)")
        narrow = first.replace(" judresnis", "\njudresnis")  # siauram paveikslui
        ax.set_title(f"{narrow}\n{second}")
        fig.savefig(FIGURES / "2_sezonai_straipsniui.pdf")
        plt.close(fig)

    with plt.rc_context(SLIDE):
        fig, ax = plt.subplots(figsize=(16, 9))
        draw_seasons(ax, season, label_gap=9)
        ax.set_xlabel("2023–2025 m. vidurkis")
        ax.set_title(f"{first}\n{second}")
        fig.savefig(FIGURES / "2_sezonai_skaidrei.png", dpi=120)
        plt.close(fig)


def plot_ranking(listings):
    """Reitingas: po tris brangiausius kiekvieno miesto rajonus."""
    groups = comparable_prices(listings).groupby(["city", "neighbourhood"])["price_eur"]
    areas = groups.agg(["median", "size"]).query("size >= 50").reset_index()
    top = areas.sort_values("median", ascending=False).groupby("city").head(3)
    top = top.sort_values("median").reset_index(drop=True)

    fig, ax = plt.subplots(figsize=(183 * MM, 115 * MM))
    ax.barh(top.index, top["median"], color=top["city"].map(COLORS))
    for row, area in top.iterrows():
        ax.text(area["median"] + 4, row, number(area["median"], 0), va="center")
    labels = top["neighbourhood"] + " (" + top["city"].map(NAMES) + ")"
    ax.set_yticks(top.index, labels)
    ax.set_xlabel("Vidurinė kaina už naktį (€), rajonai su bent 50 skelbimų")

    if set(top["city"].tail(3)) == {"Barcelona"}:
        title = "Trys brangiausi Barselonos rajonai lenkia visus kitų miestų rajonus"
    else:
        title = f"Brangiausias rajonas yra {WHERE[top['city'].iloc[-1]]}"
    fig.suptitle(title, x=0.01, ha="left", fontsize=11, fontweight="bold")
    fig.savefig(FIGURES / "3_rajonai.png")
    plt.close(fig)


def add_distance(listings):
    """Prideda atstumą (km) iki miesto skelbimų vidurio taško."""
    table = listings.copy()
    centre = table.groupby("city")[["latitude", "longitude"]].transform("median")
    km = 111.2  # vienas platumos laipsnis kilometrais
    table["north"] = (table["latitude"] - centre["latitude"]) * km
    table["east"] = (table["longitude"] - centre["longitude"]) * km * np.cos(np.radians(centre["latitude"]))
    table["distance"] = np.hypot(table["north"], table["east"])
    return table


def plot_maps(listings):
    """Erdvė: skelbimų vietos, visi miestai tuo pačiu masteliu."""
    table = add_distance(listings)
    near = (table["distance"] <= 2).groupby(table["city"]).mean() * 100
    near = near.sort_values(ascending=False)

    fig, axes = plt.subplots(1, 5, figsize=(183 * MM, 62 * MM), sharex=True, sharey=True)
    for ax, city in zip(axes, near.index):
        points = table[table["city"] == city]
        ax.scatter(points["east"], points["north"], s=0.6, color=COLORS[city],
                   alpha=0.3, linewidths=0, rasterized=True)
        ax.add_patch(plt.Circle((0, 0), 2, fill=False, color="black", linewidth=1))
        ax.set_title(f"{NAMES[city]}\n{number(near[city], 0)} %", fontsize=9, loc="center")
        ax.set_aspect("equal")
        ax.set_xlim(-8, 8)
        ax.set_ylim(-8, 8)
        ax.set_xticks([-5, 0, 5])
        ax.set_yticks([-5, 0, 5])
    axes[0].set_ylabel("Į šiaurę (km)")
    axes[2].set_xlabel("Į rytus nuo skelbimų vidurio taško (km)\n"
                       "Apskritimas – 2 km spindulys, % – skelbimų dalis jame. Tolimesni nei 8 km taškai nerodomi.")
    first, last = near.index[0], near.index[-1]
    fig.suptitle(
        f"{WHERE[first]} {number(near[first], 0)} % skelbimų telpa 2 km spinduliu, "
        f"{WHERE[last]} – tik {number(near[last], 0)} %",
        x=0.01, ha="left", fontsize=11, fontweight="bold")
    fig.savefig(FIGURES / "4_zemelapiai.png")
    plt.close(fig)


def plot_history(monthly):
    """Maži daugikliai: atsiliepimai per metus, po langelį kiekvienam miestui."""
    table = monthly[monthly["month"].dt.year.between(2016, 2025)]
    yearly = table.groupby([table["month"].dt.year, "city"])["n_reviews"].sum().unstack()
    index = yearly / yearly.loc[2019] * 100
    drop = 100 - index.loc[2020]
    order = drop.sort_values(ascending=False).index
    worst = order[0]

    fig, axes = plt.subplots(1, 5, figsize=(183 * MM, 92 * MM), sharex=True, sharey=True)
    for ax, city in zip(axes, order):
        ax.axhline(100, color="0.75", linewidth=1, zorder=0)
        ax.plot(index.index, index[city], color=COLORS[city], linewidth=2)
        ax.plot(2020, index.loc[2020, city], "o", color="black", markersize=4)
        ax.annotate(f"−{number(drop[city], 0)} %", (2020, index.loc[2020, city]),
                    xytext=(4, -3), textcoords="offset points", va="top", fontweight="bold")
        ax.set_title(NAMES[city], fontsize=9, loc="center")
        ax.set_xticks([2016, 2020, 2024])
    axes[0].set_ylim(0, index.max().max() * 1.05)  # bendra visiems langeliams
    axes[0].set_ylabel("Atsiliepimai (2019 m. = 100)")
    axes[2].set_xlabel("Metai\nSkaičiuojami tik dabar veikiančių skelbimų atsiliepimai, "
                       "todėl augimas atrodo didesnis, nei buvo")
    start = "2020 m. atsiliepimų sumažėjo visuose miestuose, labiausiai" if (drop > 0).all() else "2020 m. atsiliepimų labiausiai sumažėjo"
    fig.suptitle(f"{start} {WHERE[worst]}", x=0.01, ha="left", fontsize=11, fontweight="bold")
    fig.savefig(FIGURES / "5_istorija.png")
    plt.close(fig)


def main():
    listings = pd.read_csv(PROCESSED / "listings.csv")
    monthly = pd.read_csv(PROCESSED / "reviews_monthly.csv", parse_dates=["month"])
    FIGURES.mkdir(exist_ok=True)
    with plt.rc_context(STYLE):
        plot_prices(listings)
        plot_seasons(monthly)
        plot_ranking(listings)
        plot_maps(listings)
        plot_history(monthly)
    print("Paveikslai:", ", ".join(sorted(path.name for path in FIGURES.glob("*.p*"))))


if __name__ == "__main__":
    main()
