from __future__ import annotations

import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch

from financial_report import markets, store, timeseries


def yields_points() -> list[timeseries.SeriesPoint]:
    return [
        timeseries.SeriesPoint(
            "2026-11-10",
            {"us2y": 4.73, "us5y": 4.81, "us10y": 4.98, "us30y": 5.35},
        )
    ]


def futures_points() -> list[timeseries.SeriesPoint]:
    return [
        timeseries.SeriesPoint(
            "2026-11-11",
            {"gold": 3994.2, "wti": 86.42, "brent": 92.58},
        )
    ]


def dollar_points() -> list[timeseries.SeriesPoint]:
    return [timeseries.SeriesPoint("2026-11-24", {"dxy": 103.81})]


def crypto_points() -> list[timeseries.SeriesPoint]:
    return [
        timeseries.SeriesPoint(
            "2026-12-02",
            {"btc_krw": 79565000.0, "btc_usd": 58934.83},
        ),
        timeseries.SeriesPoint("2026-12-03", {"btc_usd": 57251.0}),
    ]


def vti_points() -> list[timeseries.SeriesPoint]:
    return [timeseries.SeriesPoint("2026-12-02", {"vti": 364.51})]


class RunFetchMarketsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.temp.name)
        self.now = datetime(2026, 11, 12, 11, 30, tzinfo=store.KST)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def test_writes_each_group(self) -> None:
        code = markets.run_fetch_markets(
            self.data_dir,
            ("yields", "futures"),
            now=self.now,
            sources_by_group={
                "yields": [("fake-yields", yields_points)],
                "futures": [("fake-futures", futures_points)],
            },
        )

        self.assertEqual(code, 0)
        yields = timeseries.load(self.data_dir / "yields.json")
        futures = timeseries.load(self.data_dir / "futures.json")
        assert yields and futures
        self.assertEqual(yields["source"], "fake-yields")
        self.assertEqual(futures["source"], "fake-futures")
        self.assertEqual(yields["points"][0]["us2y"], 4.73)
        self.assertEqual(yields["points"][0]["us10y"], 4.98)

    def test_writes_dollar_group(self) -> None:
        code = markets.run_fetch_markets(
            self.data_dir,
            ("dollar",),
            now=self.now,
            sources_by_group={"dollar": [("yahoo", dollar_points)]},
        )

        self.assertEqual(code, 0)
        payload = timeseries.load(self.data_dir / "dollar.json")
        assert payload
        self.assertEqual(payload["source"], "yahoo")
        self.assertEqual(payload["kind"], "dollar")
        self.assertEqual(payload["series"], ["dxy"])
        self.assertEqual(payload["points"][0]["dxy"], 103.81)

    def test_writes_crypto_and_stocks_groups(self) -> None:
        code = markets.run_fetch_markets(
            self.data_dir,
            ("crypto", "stocks"),
            now=self.now,
            sources_by_group={
                "crypto": [("upbit+binance-us", crypto_points)],
                "stocks": [("yahoo", vti_points)],
            },
        )

        self.assertEqual(code, 0)
        crypto = timeseries.load(self.data_dir / "crypto.json")
        stocks = timeseries.load(self.data_dir / "stocks.json")
        assert crypto and stocks
        self.assertEqual(crypto["source"], "upbit+binance-us")
        self.assertEqual(crypto["kind"], "crypto")
        self.assertEqual(crypto["series"], ["btc_krw", "btc_usd"])
        self.assertEqual(crypto["points"][0]["btc_krw"], 79565000.0)
        self.assertEqual(crypto["points"][1], {
            "date": "2026-12-03",
            "btc_usd": 57251.0,
        })
        self.assertEqual(stocks["source"], "yahoo")
        self.assertEqual(stocks["kind"], "stocks")
        self.assertEqual(stocks["series"], ["vti"])
        self.assertEqual(stocks["points"][0]["vti"], 364.51)

    def test_falls_back_to_the_second_source(self) -> None:
        def broken() -> list[timeseries.SeriesPoint]:
            raise RuntimeError("blocked")

        code = markets.run_fetch_markets(
            self.data_dir,
            ("yields",),
            now=self.now,
            sources_by_group={
                "yields": [
                    ("treasury", broken),
                    ("backup", yields_points),
                ]
            },
        )

        self.assertEqual(code, 0)
        payload = timeseries.load(self.data_dir / "yields.json")
        assert payload
        self.assertEqual(payload["source"], "backup")

    def test_dollar_falls_back_when_yahoo_fails(self) -> None:
        def broken() -> list[timeseries.SeriesPoint]:
            raise RuntimeError("blocked")

        code = markets.run_fetch_markets(
            self.data_dir,
            ("dollar",),
            now=self.now,
            sources_by_group={
                "dollar": [
                    ("yahoo", broken),
                    ("frankfurter+dxy", dollar_points),
                ]
            },
        )

        self.assertEqual(code, 0)
        payload = timeseries.load(self.data_dir / "dollar.json")
        assert payload
        self.assertEqual(payload["source"], "frankfurter+dxy")
        self.assertEqual(
            payload["points"][0],
            {"date": "2026-11-24", "dxy": 103.81},
        )

    def test_failed_group_keeps_existing_file(self) -> None:
        original = timeseries.merge(
            None,
            yields_points(),
            "original",
            markets.GROUPS["yields"].series,
            kind="yields",
            updated_at=self.now,
        )
        timeseries.save(self.data_dir / "yields.json", original)

        def broken() -> list[timeseries.SeriesPoint]:
            raise RuntimeError("blocked")

        code = markets.run_fetch_markets(
            self.data_dir,
            ("yields",),
            now=self.now,
            sources_by_group={"yields": [("treasury", broken)]},
        )

        self.assertEqual(code, 1)
        payload = timeseries.load(self.data_dir / "yields.json")
        assert payload
        self.assertEqual(payload, original)

    def test_fresh_group_is_skipped(self) -> None:
        original = timeseries.merge(
            None,
            yields_points(),
            "original",
            markets.GROUPS["yields"].series,
            kind="yields",
            updated_at=self.now,
        )
        timeseries.save(self.data_dir / "yields.json", original)
        fetch = Mock()

        code = markets.run_fetch_markets(
            self.data_dir,
            ("yields",),
            skip_if_fresh=180,
            now=self.now,
            sources_by_group={"yields": [("treasury", fetch)]},
        )

        self.assertEqual(code, 0)
        fetch.assert_not_called()

    def test_force_overrides_fresh_check(self) -> None:
        original = timeseries.merge(
            None,
            yields_points(),
            "original",
            markets.GROUPS["yields"].series,
            kind="yields",
            updated_at=self.now,
        )
        timeseries.save(self.data_dir / "yields.json", original)

        code = markets.run_fetch_markets(
            self.data_dir,
            ("yields",),
            skip_if_fresh=180,
            force=True,
            now=self.now,
            sources_by_group={"yields": [("backup", yields_points)]},
        )

        self.assertEqual(code, 0)
        payload = timeseries.load(self.data_dir / "yields.json")
        assert payload
        self.assertEqual(payload["source"], "backup")

    def test_corrupt_file_is_reported_without_crashing(self) -> None:
        (self.data_dir / "yields.json").write_text("{not json")

        code = markets.run_fetch_markets(
            self.data_dir,
            ("yields",),
            now=self.now,
            sources_by_group={"yields": [("backup", yields_points)]},
        )

        self.assertEqual(code, 1)
        self.assertEqual(
            (self.data_dir / "yields.json").read_text(), "{not json"
        )


class BuildSourcesTests(unittest.TestCase):
    def test_yields_series_include_the_two_year(self) -> None:
        self.assertEqual(
            markets.GROUPS["yields"].series,
            ("us2y", "us5y", "us10y", "us30y"),
        )

    def test_yields_use_treasury(self) -> None:
        self.assertEqual(
            [name for name, _ in markets.build_sources("yields", 1200)],
            ["treasury"],
        )

    def test_futures_prefer_sina_then_eastmoney(self) -> None:
        self.assertEqual(
            [name for name, _ in markets.build_sources("futures", 1200)],
            ["sina", "eastmoney"],
        )

    def test_dollar_series_is_dxy(self) -> None:
        self.assertEqual(markets.GROUPS["dollar"].series, ("dxy",))

    def test_dollar_prefers_yahoo_then_frankfurter(self) -> None:
        self.assertEqual(
            [name for name, _ in markets.build_sources("dollar", 1200)],
            ["yahoo", "frankfurter+dxy"],
        )

    def test_dollar_source_converts_quotes(self) -> None:
        quotes = {"2026-11-24": 103.81}
        with patch.object(
            markets.yahoo, "fetch_dxy", return_value=quotes
        ) as fetch:
            source = markets.build_sources("dollar", 14)[0][1]
            points = source()

        fetch.assert_called_once_with(days=14)
        self.assertEqual(
            points,
            [timeseries.SeriesPoint("2026-11-24", {"dxy": 103.81})],
        )

    def test_dollar_frankfurter_source_converts_quotes(self) -> None:
        quotes = {"2026-11-25": 104.0368}
        with patch.object(
            markets.frankfurter, "fetch_dxy", return_value=quotes
        ) as fetch:
            source = markets.build_sources("dollar", 14)[1][1]
            points = source()

        fetch.assert_called_once_with(days=14)
        self.assertEqual(
            points,
            [timeseries.SeriesPoint("2026-11-25", {"dxy": 104.0368})],
        )

    def test_crypto_series_has_krw_and_usd(self) -> None:
        self.assertEqual(
            markets.GROUPS["crypto"].series,
            ("btc_krw", "btc_usd"),
        )

    def test_crypto_uses_upbit_and_binance(self) -> None:
        self.assertEqual(
            [name for name, _ in markets.build_sources("crypto", 1200)],
            ["upbit+binance-us"],
        )

    def test_crypto_source_merges_partial_dates(self) -> None:
        with (
            patch.object(
                markets.upbit,
                "fetch_btc_krw",
                return_value={"2026-12-02": 79565000.0},
            ) as upbit_fetch,
            patch.object(
                markets.binance,
                "fetch_btc_usd",
                return_value={
                    "2026-12-02": 58934.83,
                    "2026-12-03": 57251.0,
                },
            ) as binance_fetch,
        ):
            source = markets.build_sources("crypto", 14)[0][1]
            points = source()

        upbit_fetch.assert_called_once_with(days=14)
        binance_fetch.assert_called_once_with(days=14)
        self.assertEqual(
            points,
            [
                timeseries.SeriesPoint(
                    "2026-12-02",
                    {"btc_krw": 79565000.0, "btc_usd": 58934.83},
                ),
                timeseries.SeriesPoint("2026-12-03", {"btc_usd": 57251.0}),
            ],
        )

    def test_crypto_source_keeps_one_side_when_the_other_fails(self) -> None:
        with (
            patch.object(
                markets.upbit,
                "fetch_btc_krw",
                side_effect=RuntimeError("blocked"),
            ),
            patch.object(
                markets.binance,
                "fetch_btc_usd",
                return_value={"2026-12-03": 57251.0},
            ),
        ):
            source = markets.build_sources("crypto", 14)[0][1]
            points = source()

        self.assertEqual(
            points,
            [timeseries.SeriesPoint("2026-12-03", {"btc_usd": 57251.0})],
        )

    def test_stocks_series_is_vti(self) -> None:
        self.assertEqual(markets.GROUPS["stocks"].series, ("vti",))

    def test_stocks_prefer_yahoo_then_nasdaq(self) -> None:
        self.assertEqual(
            [name for name, _ in markets.build_sources("stocks", 1200)],
            ["yahoo", "nasdaq"],
        )

    def test_stocks_source_converts_quotes(self) -> None:
        quotes = {"2026-12-02": 364.51}
        with patch.object(
            markets.yahoo, "fetch_vti", return_value=quotes
        ) as fetch:
            source = markets.build_sources("stocks", 14)[0][1]
            points = source()

        fetch.assert_called_once_with(days=14)
        self.assertEqual(
            points,
            [timeseries.SeriesPoint("2026-12-02", {"vti": 364.51})],
        )

    def test_nasdaq_source_converts_quotes(self) -> None:
        quotes = {"2026-12-02": 364.51}
        with patch.object(
            markets.nasdaq, "fetch_vti", return_value=quotes
        ) as fetch:
            source = markets.build_sources("stocks", 14)[1][1]
            points = source()

        fetch.assert_called_once_with(days=14)
        self.assertEqual(
            points,
            [timeseries.SeriesPoint("2026-12-02", {"vti": 364.51})],
        )

    def test_etf1489_group_uses_kis_source(self) -> None:
        self.assertEqual(markets.GROUPS["etf1489"].series, ("etf1489",))
        self.assertEqual(markets.GROUPS["etf1489"].filename, "etf1489.json")
        self.assertEqual(
            [name for name, _ in markets.build_sources("etf1489", 1200)],
            ["kis"],
        )

    def test_etf1489_source_converts_quotes(self) -> None:
        quotes = {"2026-12-02": 3527.0}
        with patch.object(
            markets.kis, "fetch_etf1489", return_value=quotes
        ) as fetch:
            source = markets.build_sources("etf1489", 14)[0][1]
            points = source()

        fetch.assert_called_once_with(days=14)
        self.assertEqual(
            points,
            [timeseries.SeriesPoint("2026-12-02", {"etf1489": 3527.0})],
        )


if __name__ == "__main__":
    unittest.main()
