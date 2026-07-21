# Currency Converter

A command-line currency converter that fetches real, live exchange rates
from the [Frankfurter API](https://frankfurter.dev) — a free, key-free
service backed by the European Central Bank's daily reference rates.

This started as a course exercise (parsing a currency JSON response by hand
with string slicing, against a private class API). This version replaces
that with `requests` + `json` against a public API, so it actually runs for
anyone who clones the repo — no API key required.

## Features

- Convert any amount between ~30 supported currencies
- Use today's live rate or a historical rate for any past date
- List all supported currency codes
- Full unit test suite (mocked, runs offline)

## Setup

```bash
pip install -r requirements.txt
```

## Usage

Convert 100 USD to EUR at today's rate:

```bash
python currency_cli.py convert 100 USD EUR
```

Convert using a historical rate:

```bash
python currency_cli.py convert 50 GBP JPY --date 2024-01-15
```

List all supported currencies:

```bash
python currency_cli.py list
```

Or just run it with no arguments for an interactive prompt:

```bash
python currency_cli.py
```

## Running tests

```bash
python -m unittest test_currency_api.py -v
```

## Project structure

| File                  | Purpose                                      |
|-----------------------|-----------------------------------------------|
| `currency_api.py`     | Core module: talks to the Frankfurter API     |
| `currency_cli.py`     | Command-line interface built on top of it     |
| `test_currency_api.py`| Unit tests (mocked HTTP calls)                |

## Notes

The `legacy/` folder (if present) contains the original coursework version,
which parsed JSON manually with string slicing against a private class API
endpoint and is kept only for reference — it is not runnable outside the
course environment.
