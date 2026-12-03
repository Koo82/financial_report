from __future__ import annotations

import unittest
from datetime import UTC, date, datetime, timedelta
from unittest.mock import patch

from financial_report import binance
from financial_report.net import FetchError


def kline(day: date, close: float) -> list:
    opened = int(
        datetime(
            day.year,
            day.month,
            day.day,
            tzinfo=UTC,
        ).timestamp()
        * 1000
    )
    return [opened, "0", "0", "0", str(close), "0", opened + binance.DAY_MS - 1]


def page(start: date, count: int) -> list[list]:
    return [
        kline(start + timedelta(days=index), 50000.0 + index)
        for index in range(count)
    ]


class ParseKlinesTests(unittest.TestCase):
    def test_parses_close_and_skips_bad_rows(self) -> None:
        rows = [
            kline(date(2026, 11, 10), 58934.83),
            ["bad", "0", "0", "0", "1"],
            [kline(date(2026, 11, 11), 57251.0)[0], "0", "0", "0", None],
        ]
        self.assertEqual(
            binance.parse_klines(rows),
            {"2026-11-10": 58934.83},
        )

    def test_bad_payload_raises(self) -> None:
        with self.assertRaises(binance.BinanceError):
            binance.parse_klines({"code": -1121, "msg": "Invalid symbol"})
        with self.assertRaises(binance.BinanceError):
            binance.parse_klines([])


class FetchTests(unittest.TestCase):
    def test_uses_btcusd_on_binance_us_and_pages(self) -> None:
        calls: list[str] = []
        now = datetime(2026, 12, 3, tzinfo=UTC)
        first = page(date(2024, 1, 1), binance.MAX_LIMIT)
        second = page(date(2026, 9, 27), 2)

        def fake(url: str, **_: object) -> list[list]:
            calls.append(url)
            return first if len(calls) == 1 else second

        with patch.object(binance, "get_json", side_effect=fake):
            quotes = binance.fetch_btc_usd(
                days=1200,
                now=now,
                sleep=lambda _: None,
            )

        self.assertEqual(len(quotes), binance.MAX_LIMIT + 2)
        self.assertEqual(len(calls), 2)
        self.assertTrue(calls[0].startswith("https://api.binance.us/"))
        self.assertIn("symbol=BTCUSD", calls[0])
        self.assertIn("interval=1d", calls[0])
        self.assertIn("startTime=", calls[1])

    def test_failed_request_raises_binance_error(self) -> None:
        with (
            patch.object(
                binance,
                "get_json",
                side_effect=FetchError("blocked"),
            ),
            self.assertRaises(binance.BinanceError),
        ):
            binance.fetch_btc_usd(days=30, sleep=lambda _: None)


if __name__ == "__main__":
    unittest.main()
