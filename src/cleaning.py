"""Valymo funkcijos. Kiekviena sutvarko vieną vertę.

Pavyzdžių patikrinimas:  python -m doctest src/cleaning.py
(jei nieko neparašo, visi pavyzdžiai teisingi)
"""

import json
import html
import re

MAX_PRICE = 10_000  # didesnė kaina už naktį laikoma įtartina


def parse_price(text):
    """Kainą iš teksto paverčia skaičiumi.

    >>> parse_price("$1,234.50")
    1234.5

    Blogas atvejis: kainos nėra arba tai ne skaičius.

    >>> parse_price("nežinoma") is None
    True
    >>> parse_price(float("nan")) is None
    True
    """
    if not isinstance(text, str):
        return None
    cleaned = text.replace("$", "").replace(",", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return None


def is_suspicious_price(price):
    """Pasako, ar kaina įtartina: 0 ar mažesnė arba didesnė už MAX_PRICE.

    >>> is_suspicious_price(130.0)
    False

    Blogi atvejai:

    >>> is_suspicious_price(58412.0)
    True
    >>> is_suspicious_price(0)
    True
    """
    return price <= 0 or price > MAX_PRICE


def parse_bathrooms(text):
    """Iš vonios aprašymo ištraukia vonių skaičių.

    >>> parse_bathrooms("1.5 shared baths")
    1.5

    Blogas atvejis: skaičiaus nėra, bet „half-bath“ reiškia pusę vonios.

    >>> parse_bathrooms("Shared half-bath")
    0.5
    >>> parse_bathrooms(None) is None
    True
    """
    if not isinstance(text, str):
        return None
    number = re.search(r"\d+(\.\d+)?", text)
    if number:
        return float(number.group())
    if "half-bath" in text.lower():
        return 0.5
    return None


def clean_name(text):
    """Sutvarko skelbimo pavadinimą: HTML likučius ir nereikalingus tarpus.

    >>> clean_name("Old Town flat")
    'Old Town flat'

    Blogas atvejis: pavadinime liko HTML kodas.

    >>> clean_name("Bed &amp; Breakfast<br />  Riga ")
    'Bed & Breakfast Riga'
    """
    if not isinstance(text, str):
        return None
    without_tags = re.sub(r"<br\s*/?>", " ", text)
    return " ".join(html.unescape(without_tags).split())


def fix_encoding(text):
    """Atstato tekstą, kurio raidės buvo perskaitytos neteisinga koduote.

    >>> fix_encoding("Gràcia")
    'Gràcia'

    Blogi atvejai: UTF-8 tekstas (Ryga) ir senos Mac koduotės tekstas (Viena).

    >>> fix_encoding("Vecpils\\xc4\\x93ta")
    'Vecpilsēta'
    >>> fix_encoding("D\\x9abling")
    'Döbling'
    """
    if not isinstance(text, str):
        return None
    # Šie nematomi ženklai tikrame tekste nevartojami: tai sugadinimo požymis.
    looks_mac = re.search(r"[\x80-\x9f]", text)
    try:
        return text.encode("latin-1").decode("utf-8")
    except UnicodeDecodeError:
        return text.encode("latin-1").decode("mac_roman") if looks_mac else text
    except UnicodeEncodeError:
        return text


def currency(text):
    """Perskaito pasiūlymo valiutą. Nežinomos valiutos nespėja.

    >>> currency('{"quote":{"currency":"EUR"}}')
    'EUR'
    >>> currency('{"quote":null}') is None
    True
    >>> currency("sugadinta") is None
    True
    """
    if not isinstance(text, str):
        return None
    try:
        quote = json.loads(text).get("quote") or {}
        return quote.get("currency")
    except (ValueError, AttributeError):
        return None
