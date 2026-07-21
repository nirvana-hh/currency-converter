#!/usr/bin/env python3
"""
currency_cli.py

Command-line interface for the currency_api module.

Usage examples:
    python currency_cli.py convert 100 USD EUR
    python currency_cli.py convert 50 GBP JPY --date 2024-01-15
    python currency_cli.py list
    python currency_cli.py            # interactive mode, prompts for input

Author: Hui Deng
"""
import argparse
import sys

import currency_api as currency


def run_convert(amount: float, src: str, dst: str, on: str) -> int:
    try:
        result = currency.convert(amount, src, dst, on)
    except (currency.CurrencyError, TypeError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    label = "today's rate" if on == "latest" else f"the rate on {on}"
    print(f"{amount:,.2f} {src.upper()} = {result:,.4f} {dst.upper()} ({label})")
    return 0


def run_list() -> int:
    try:
        currencies = currency.get_supported_currencies()
    except currency.CurrencyError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    for code, name in sorted(currencies.items()):
        print(f"{code}  {name}")
    return 0


def run_interactive() -> int:
    src = input("3-letter code for original currency: ").strip()
    dst = input("3-letter code for the new currency: ").strip()
    amt = float(input("Amount of the original currency: ").strip())
    return run_convert(amt, src, dst, on="latest")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert between currencies using live/historical exchange rates."
    )
    subparsers = parser.add_subparsers(dest="command")

    convert_parser = subparsers.add_parser("convert", help="Convert an amount between two currencies")
    convert_parser.add_argument("amount", type=float, help="amount to convert")
    convert_parser.add_argument("src", help="currency code to convert from, e.g. USD")
    convert_parser.add_argument("dst", help="currency code to convert to, e.g. EUR")
    convert_parser.add_argument(
        "--date",
        dest="on",
        default="latest",
        help="use the rate from this date (YYYY-MM-DD) instead of the latest rate",
    )

    subparsers.add_parser("list", help="List all supported currency codes")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "convert":
        return run_convert(args.amount, args.src, args.dst, args.on)
    if args.command == "list":
        return run_list()
    return run_interactive()


if __name__ == "__main__":
    raise SystemExit(main())
