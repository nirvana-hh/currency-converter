"""
currency_api.py

A small client for the Frankfurter currency exchange rate API
(https://frankfurter.dev), a free, key-free service backed by the European
Central Bank's daily reference rates.

This module replaces an earlier prototype that hand-parsed a proprietary
course JSON API with manual string slicing. It uses the standard `requests`
library and Python's built-in `json` module, and it talks to a real, public
API so the code actually works for anyone who clones the repository.

Author: Hui Deng
"""
from __future__ import annotations

from datetime import date as _date
from typing import Dict, Optional

import requests

BASE_URL = "https://api.frankfurter.dev/v1"
REQUEST_TIMEOUT = 10  # seconds

# Simple in-process cache so a run that checks several rates, or validates
# several currency codes, does not hit the network more than necessary.
_currency_cache: Optional[Dict[str, str]] = None


class CurrencyError(Exception):
    """Raised when a currency lookup or conversion cannot be completed."""


def get_supported_currencies() -> Dict[str, str]:
    """
    Returns a dict mapping 3-letter currency codes to their full names,
    e.g. {"USD": "United States Dollar", "EUR": "Euro", ...}.

    Results are cached after the first successful call.

    Raises CurrencyError if the service cannot be reached.
    """
    global _currency_cache
    if _currency_cache is not None:
        return _currency_cache

    try:
        response = requests.get(f"{BASE_URL}/currencies", timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as e:
        raise CurrencyError(f"Could not reach the currency service: {e}") from e

    _currency_cache = response.json()
    return _currency_cache


def is_valid_currency(code: str) -> bool:
    """
    Returns True if `code` is a supported 3-letter currency code
    (case-insensitive), False otherwise.

    Parameter code: the currency code to validate
    Precondition: code is a string
    """
    if not isinstance(code, str):
        raise TypeError(f"{code!r} is not a string")

    currencies = get_supported_currencies()
    return code.upper() in currencies


def get_exchange_rate(src: str, dst: str, on: str = "latest") -> float:
    """
    Returns the exchange rate for converting one unit of `src` into `dst`.

    Parameter src: the currency code to convert from (e.g. "USD")
    Precondition: src is a string for a supported currency code

    Parameter dst: the currency code to convert to (e.g. "EUR")
    Precondition: dst is a string for a supported currency code

    Parameter on: the date to fetch the rate for, in "YYYY-MM-DD" format,
    or "latest" (the default) for the most recent published rate
    Precondition: on is "latest" or a valid ISO date string not in the future
    """
    src, dst = src.upper(), dst.upper()

    if not is_valid_currency(src):
        raise CurrencyError(f"{src!r} is not a supported currency code")
    if not is_valid_currency(dst):
        raise CurrencyError(f"{dst!r} is not a supported currency code")

    endpoint = "latest" if on == "latest" else on
    try:
        response = requests.get(
            f"{BASE_URL}/{endpoint}",
            params={"base": src, "symbols": dst},
            timeout=REQUEST_TIMEOUT,
        )
    except requests.RequestException as e:
        raise CurrencyError(f"Could not reach the currency service: {e}") from e

    if response.status_code == 404:
        raise CurrencyError(f"No exchange rate data found for date {on!r}")
    try:
        response.raise_for_status()
    except requests.RequestException as e:
        raise CurrencyError(f"Currency service error: {e}") from e

    data = response.json()
    rates = data.get("rates", {})
    if dst not in rates:
        raise CurrencyError(f"No rate returned for {src} -> {dst}")

    return float(rates[dst])


def convert(amt: float, src: str, dst: str, on: str = "latest") -> float:
    """
    Returns the amount of currency received when converting `amt` of
    currency `src` into currency `dst`.

    Parameter amt: the amount of src currency to convert
    Precondition: amt is an int or float

    Parameter src: the currency code to convert from
    Precondition: src is a string for a supported currency code

    Parameter dst: the currency code to convert to
    Precondition: dst is a string for a supported currency code

    Parameter on: the date to use for the rate, "YYYY-MM-DD" or "latest"
    """
    if not isinstance(amt, (int, float)):
        raise TypeError(f"{amt!r} is not an int or float")

    rate = get_exchange_rate(src, dst, on)
    return amt * rate


def today() -> str:
    """Returns today's date as an ISO string, useful for --date validation."""
    return _date.today().isoformat()
