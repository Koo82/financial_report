from __future__ import annotations

import unittest
from datetime import date, timedelta
from unittest.mock import patch

from financial_report import upbit
from financial_report.net import FetchError


def candle(day: date, close: float) -> dict:
    return {
        "market": upbit.MARKET,
        "candle_date_time_utc": f"{day.isoformat()}T00:00:00",
        "trade_price": close,
    }


def page(start: date, count: int) -> list[dict]:
    return [
        candle(start + timedelta(days=index), 1000.0 + index)
        for index in range(count)
    ]


class ParseCandlesTests(unittest.TestCase):
    def test_parses_close_and_skips_bad_rows(self) -> None:
        rows = [
            candle(date(2026, 11, 10), 79565000.0),
            {"candle_date_time_utc": "bad", "trade_price": 1},
            {"candle_date_time_utc": "2026-11-11T00:00:00", "trade_price": None},
        ]
        self.assertEqual(
            upbit.parse_candles(rows),
            {"2026-11-10": 79565000.0},
        )

    def test_bad_payload_raises(self) -> None:
        with self.assertRaises(upbit.UpbitError):
            upbit.parse_candles({"market": upbit.MARKET})
        with self.assertRaises(upbit.UpbitError):
            upbit.parse_candles([])


class FetchTests(unittest.TestCase):
    def test_pages_until_a_short_response(self) -> None:
        calls: list[str] = []
        first = page(date(2026, 1, 1), 200)
        second = page(date(2025, 12, 30), 2)

        def fake(url: str, **_: object) -> list[dict]:
            calls.append(url)
            return first if len(calls) == 1 else second

        with patch.object(upbit, "get_json", side_effect=fake):
            quotes = upbit.fetch_btc_krw(days=400, sleep=lambda _: None)

        self.assertEqual(len(quotes), 202)
        self.assertEqual(len(calls), 2)
        self.assertIn("market=KRW-BTC", calls[0])
        self.assertIn("to=2026-01-01T00%3A00%3A00Z", calls[1])

    def test_failed_request_raises_upbit_error(self) -> None:
        with (
            patch.object(upbit, "get_json", side_effect=FetchError("blocked")),
            self.assertRaises(upbit.UpbitError),
        ):
            upbit.fetch_btc_krw(days=30, sleep=lambda _: None)


if __name__ == "__main__":
    unittest.main()
