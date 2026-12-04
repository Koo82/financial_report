from __future__ import annotations

import unittest

from financial_report import frankfurter


class ParseFrankfurterTests(unittest.TestCase):
    def test_latest_shape_converts_cross_rates(self) -> None:
        payload = {
            "amount": 1.0,
            "base": "KRW",
            "date": "2026-11-10",
            "rates": {"JPY": 0.11813, "USD": 0.00074682},
        }
        points = frankfurter.parse_payload(payload)
        self.assertEqual(len(points), 1)
        self.assertEqual(points[0].date, "2026-11-10")
        self.assertAlmostEqual(points[0].usd_krw, 1339.01, places=2)
        self.assertAlmostEqual(points[0].jpy_krw_100, 846.52, places=2)
        self.assertAlmostEqual(
            points[0].usd_jpy, 0.11813 / 0.00074682, places=4
        )

    def test_range_shape_is_sorted(self) -> None:
        payload = {
            "base": "KRW",
            "rates": {
                "2026-11-10": {"JPY": 0.11813, "USD": 0.00074682},
                "2026-11-09": {"JPY": 0.11728, "USD": 0.00074251},
            },
        }
        points = frankfurter.parse_payload(payload)
        self.assertEqual([p.date for p in points], ["2026-11-09", "2026-11-10"])

    def test_invalid_rows_are_skipped(self) -> None:
        payload = {
            "rates": {
                "2026-11-10": {"JPY": 0, "USD": 0.00074682},
                "bad-date": {"JPY": 0.11813, "USD": 0.00074682},
                "2026-11-11": {"JPY": 0.11813},
            }
        }
        with self.assertRaises(frankfurter.FrankfurterError):
            frankfurter.parse_payload(payload)

    def test_missing_rates_raises(self) -> None:
        with self.assertRaises(frankfurter.FrankfurterError):
            frankfurter.parse_payload({"error": "nope"})


def usd_row() -> dict[str, float]:
    return {
        "CAD": 1.4257,
        "CHF": 0.84285,
        "EUR": 0.91684,
        "GBP": 0.76596,
        "JPY": 159.87,
        "SEK": 10.265,
    }


class ComputeDxyTests(unittest.TestCase):
    def test_rebuilds_ice_index_from_usd_rates(self) -> None:
        self.assertAlmostEqual(frankfurter.compute_dxy(usd_row()), 104.2915, places=4)

    def test_missing_rate_returns_none(self) -> None:
        self.assertIsNone(frankfurter.compute_dxy({"EUR": 1.0}))

    def test_nonpositive_rate_returns_none(self) -> None:
        row = usd_row()
        row["EUR"] = 0
        self.assertIsNone(frankfurter.compute_dxy(row))


class ParseDxyPayloadTests(unittest.TestCase):
    def test_range_shape_is_sorted(self) -> None:
        payload = {
            "base": "USD",
            "rates": {
                "2026-12-01": usd_row(),
                "2026-11-25": {
                    "CAD": 1.4258,
                    "CHF": 0.83082,
                    "EUR": 0.91449,
                    "GBP": 0.76571,
                    "JPY": 159.32,
                    "SEK": 10.2775,
                },
            },
        }
        series = frankfurter.parse_dxy_payload(payload)
        self.assertEqual(list(series), sorted(series))
        self.assertAlmostEqual(series["2026-11-25"], 104.0368, places=4)

    def test_latest_shape_is_supported(self) -> None:
        payload = {
            "base": "USD",
            "date": "2026-11-25",
            "rates": usd_row(),
        }
        series = frankfurter.parse_dxy_payload(payload)
        self.assertEqual(list(series), ["2026-11-25"])

    def test_missing_rates_raises(self) -> None:
        with self.assertRaises(frankfurter.FrankfurterError):
            frankfurter.parse_dxy_payload({"error": "nope"})


if __name__ == "__main__":
    unittest.main()
