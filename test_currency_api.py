"""
Unit tests for currency_api.py

These tests mock all HTTP calls (via unittest.mock), so they run offline
and do not depend on the live Frankfurter service being reachable.

Author: Hui Deng
"""
import unittest
from unittest.mock import patch, MagicMock

import currency_api as currency


SAMPLE_CURRENCIES = {"USD": "United States Dollar", "EUR": "Euro", "GBP": "British Pound"}


def make_response(json_data, status_code=200):
    """Builds a fake requests.Response-like object for mocking."""
    mock_resp = MagicMock()
    mock_resp.status_code = status_code
    mock_resp.json.return_value = json_data
    if status_code >= 400:
        mock_resp.raise_for_status.side_effect = Exception(f"HTTP {status_code}")
    else:
        mock_resp.raise_for_status.return_value = None
    return mock_resp


class TestCurrencyApi(unittest.TestCase):

    def setUp(self):
        # Reset the module-level cache before every test so tests don't leak
        # state into each other.
        currency._currency_cache = None

    @patch("currency_api.requests.get")
    def test_get_supported_currencies(self, mock_get):
        mock_get.return_value = make_response(SAMPLE_CURRENCIES)

        result = currency.get_supported_currencies()
        self.assertEqual(result, SAMPLE_CURRENCIES)
        mock_get.assert_called_once()

    @patch("currency_api.requests.get")
    def test_get_supported_currencies_is_cached(self, mock_get):
        mock_get.return_value = make_response(SAMPLE_CURRENCIES)

        currency.get_supported_currencies()
        currency.get_supported_currencies()
        # Only the first call should hit the network.
        self.assertEqual(mock_get.call_count, 1)

    @patch("currency_api.requests.get")
    def test_is_valid_currency_true(self, mock_get):
        mock_get.return_value = make_response(SAMPLE_CURRENCIES)
        self.assertTrue(currency.is_valid_currency("usd"))

    @patch("currency_api.requests.get")
    def test_is_valid_currency_false(self, mock_get):
        mock_get.return_value = make_response(SAMPLE_CURRENCIES)
        self.assertFalse(currency.is_valid_currency("XYZ"))

    def test_is_valid_currency_type_error(self):
        with self.assertRaises(TypeError):
            currency.is_valid_currency(123)

    @patch("currency_api.requests.get")
    def test_get_exchange_rate_success(self, mock_get):
        currencies_resp = make_response(SAMPLE_CURRENCIES)
        rate_resp = make_response({"amount": 1.0, "base": "USD", "date": "2026-01-01",
                                    "rates": {"EUR": 0.9}})
        mock_get.side_effect = [currencies_resp, rate_resp]

        rate = currency.get_exchange_rate("usd", "eur")
        self.assertEqual(rate, 0.9)

    @patch("currency_api.requests.get")
    def test_get_exchange_rate_invalid_currency(self, mock_get):
        mock_get.return_value = make_response(SAMPLE_CURRENCIES)
        with self.assertRaises(currency.CurrencyError):
            currency.get_exchange_rate("USD", "ZZZ")

    @patch("currency_api.requests.get")
    def test_get_exchange_rate_bad_date(self, mock_get):
        currencies_resp = make_response(SAMPLE_CURRENCIES)
        not_found_resp = make_response({"message": "not found"}, status_code=404)
        mock_get.side_effect = [currencies_resp, not_found_resp]

        with self.assertRaises(currency.CurrencyError):
            currency.get_exchange_rate("USD", "EUR", on="1900-01-01")

    @patch("currency_api.requests.get")
    def test_convert(self, mock_get):
        currencies_resp = make_response(SAMPLE_CURRENCIES)
        rate_resp = make_response({"amount": 1.0, "base": "USD", "date": "2026-01-01",
                                    "rates": {"EUR": 0.9}})
        mock_get.side_effect = [currencies_resp, rate_resp]

        result = currency.convert(10, "USD", "EUR")
        self.assertAlmostEqual(result, 9.0)

    def test_convert_type_error(self):
        with self.assertRaises(TypeError):
            currency.convert("ten", "USD", "EUR")

    @patch("currency_api.requests.get")
    def test_network_error_raises_currency_error(self, mock_get):
        import requests
        mock_get.side_effect = requests.ConnectionError("no network")

        with self.assertRaises(currency.CurrencyError):
            currency.get_supported_currencies()


if __name__ == "__main__":
    unittest.main(verbosity=2)
