from __future__ import annotations

import unittest
from datetime import UTC, datetime
from unittest.mock import patch

from financial_report import nasdaq
from financial_report.net import FetchError


def payload(rows: list[dict]) -> dict:
    return {"data": {"tradesTable": {"rows": rows}}}


class ParseHistoryTests(unittest.TestCase):
    def test_parses_nasdaq_dates_and_currency_closes(self) -> None:
        rows = [
            {"date": "12/02/2026", "close": "364.51"},
            {"date": "12/01/2026", "close": "$364.42"},
            {"date": "11/30/2026", "close": "361.08"},
            {"date": "bad", "close": "1"},
            {"date": "11/28/2026", "close": "N/A"},
        ]
        self.assertEqual(
            nasdaq.parse_history(payload(rows)),
            {
                "2026-11-30": 361.08,
                "2026-12-01": 364.42,
                "2026-12-02": 364.51,
            },
        )

    def test_bad_payload_raises(self) -> None:
        with self.assertRaises(nasdaq.NasdaqError):
            nasdaq.parse_history({"data": None})
        with self.assertRaises(nasdaq.NasdaqError):
            nasdaq.parse_history(payload([]))


class FetchTests(unittest.TestCase):
    def test_requests_the_symbol_window_and_headers(self) -> None:
        calls: list[tuple[str, dict]] = []

        def fake(url: str, **kwargs: object) -> dict:
            calls.append((url, kwargs))
            return payload([{"date": "12/02/2026", "close": "364.51"}])

        now = datetime(2026, 12, 3, tzinfo=UTC)
        with patch.object(nasdaq, "get_json", side_effect=fake):
            quotes = nasdaq.fetch_vti(days=30, now=now, sleep=lambda _: None)

        self.assertEqual(quotes, {"2026-12-02": 364.51})
        url, kwargs = calls[0]
        self.assertTrue(url.startswith("https://api.nasdaq.com/"))
        self.assertIn("assetclass=etf", url)
        self.assertIn("fromdate=2026-11-03", url)
        self.assertIn("todate=2026-12-03", url)
        self.assertEqual(kwargs["headers"], nasdaq.HEADERS)

    def test_failed_request_raises_nasdaq_error(self) -> None:
        with (
            patch.object(nasdaq, "get_json", side_effect=FetchError("blocked")),
            self.assertRaises(nasdaq.NasdaqError),
        ):
            nasdaq.fetch_vti(days=30, sleep=lambda _: None)


if __name__ == "__main__":
    unittest.main()
