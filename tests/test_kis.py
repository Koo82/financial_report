from __future__ import annotations

import os
import tempfile
import unittest
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from financial_report import kis
from financial_report.net import FetchError

_TOKEN = {"access_token": "tok-123"}


def bar(day: date, close: float) -> dict:
    return {"xymd": day.strftime("%Y%m%d"), "clos": str(close), "tvol": "1000"}


def page(end: date, count: int) -> list[dict]:
    """``count`` consecutive trading days ending on ``end``."""

    return [bar(end - timedelta(days=count - 1 - i), 1000.0 + i) for i in range(count)]


class ParseCandlesTests(unittest.TestCase):
    def test_parses_close_and_skips_bad_rows(self) -> None:
        rows = [
            {"xymd": "20261203", "clos": "3527"},
            {"xymd": "bad", "clos": "1"},
            {"xymd": "20261201", "clos": None},
            {"xymd": "20261301", "clos": "5"},  # impossible month
            {"xymd": "20261202", "clos": "0"},  # non-positive
            "junk",
        ]
        self.assertEqual(kis.parse_candles(rows), {"2026-12-03": 3527.0})

    def test_duplicate_dates_keep_last_value(self) -> None:
        rows = [
            {"xymd": "20261203", "clos": "3500"},
            {"xymd": "20261203", "clos": "3527"},
        ]
        self.assertEqual(kis.parse_candles(rows), {"2026-12-03": 3527.0})

    def test_empty_list_returns_empty(self) -> None:
        self.assertEqual(kis.parse_candles([]), {})

    def test_bad_payload_raises(self) -> None:
        with self.assertRaises(kis.KisError):
            kis.parse_candles({"output2": []})


class ConfigTests(unittest.TestCase):
    def _with_env_file(self, content: str) -> tempfile.TemporaryDirectory:
        tmp = tempfile.TemporaryDirectory()
        path = Path(tmp.name) / "finance.env"
        path.write_text(content, encoding="utf-8")
        return tmp

    def test_env_var_wins_over_file(self) -> None:
        tmp = self._with_env_file("KIS_BASE_URL=https://from-file\nKIS_APP_KEY=file-key\n")
        with patch.dict(
            os.environ, {"FINANCE_ENV": str(Path(tmp.name) / "finance.env")}
        ), patch.dict(os.environ, {"KIS_BASE_URL": "https://from-env"}):
            self.assertEqual(kis.get_base_url(), "https://from-env")
            self.assertEqual(kis.get_app_key(), "file-key")
        tmp.cleanup()

    def test_file_used_when_env_absent(self) -> None:
        tmp = self._with_env_file("KIS_BASE_URL=https://from-file/\n")
        with patch.dict(os.environ, {"FINANCE_ENV": str(Path(tmp.name) / "finance.env")}):
            os.environ.pop("KIS_BASE_URL", None)
            # trailing slash is stripped
            self.assertEqual(kis.get_base_url(), "https://from-file")
        tmp.cleanup()

    def test_default_base_when_nothing_configured(self) -> None:
        with patch.dict(
            os.environ, {"FINANCE_ENV": "/nonexistent/finance.env"}
        ):
            os.environ.pop("KIS_BASE_URL", None)
            self.assertEqual(kis.get_base_url(), kis.DEFAULT_BASE)

    def test_missing_key_raises(self) -> None:
        with patch.dict(os.environ, {"FINANCE_ENV": "/nonexistent/finance.env"}):
            os.environ.pop("KIS_APP_KEY", None)
            with self.assertRaises(kis.KisError):
                kis.get_app_key()
            os.environ.pop("KIS_APP_SECRET", None)
            with self.assertRaises(kis.KisError):
                kis.get_app_secret()


class TokenTests(unittest.TestCase):
    def test_extracts_access_token(self) -> None:
        seen: dict[str, object] = {}

        def fake_post(url: str, body: dict, **kwargs: object) -> dict:
            seen["url"] = url
            seen["body"] = body
            seen["headers"] = kwargs.get("headers")
            return {"access_token": "tok-123", "token_type": "Bearer"}

        with patch.object(kis, "post_json", side_effect=fake_post):
            token = kis.fetch_access_token("https://base", "key", "secret")

        self.assertEqual(token, "tok-123")
        self.assertEqual(seen["url"], "https://base/oauth2/tokenP")
        body = seen["body"]
        self.assertIsInstance(body, dict)
        self.assertEqual(body.get("grant_type"), "client_credentials")
        self.assertEqual(body.get("appkey"), "key")
        self.assertEqual(body.get("appsecret"), "secret")
        headers = seen["headers"]
        self.assertIsInstance(headers, dict)
        self.assertEqual(headers.get("appkey"), "key")

    def test_missing_token_raises(self) -> None:
        with (
            patch.object(kis, "post_json", return_value={"msg1": "bad key"}),
            self.assertRaises(kis.KisError),
        ):
            kis.fetch_access_token("https://base", "key", "secret")

    def test_transport_error_raises_kis_error(self) -> None:
        with (
            patch.object(kis, "post_json", side_effect=FetchError("blocked")),
            self.assertRaises(kis.KisError),
        ):
            kis.fetch_access_token("https://base", "key", "secret")

    def test_403_is_retried_after_a_pause(self) -> None:
        sleeps: list[float] = []
        attempts = {"count": 0}

        def flaky_post(url: str, body: dict, **_: object) -> dict:
            attempts["count"] += 1
            if attempts["count"] == 1:
                raise FetchError(
                    "could not fetch https://base/oauth2/tokenP: "
                    "HTTP Error 403: Forbidden"
                )
            return {"access_token": "tok-retry"}

        with patch.object(kis, "post_json", side_effect=flaky_post):
            token = kis.fetch_access_token(
                "https://base", "key", "secret", sleep=sleeps.append
            )

        self.assertEqual(token, "tok-retry")
        self.assertEqual(attempts["count"], 2)
        self.assertIn(kis.TOKEN_RETRY_DELAY_SECONDS, sleeps)

    def test_non_403_error_is_not_retried(self) -> None:
        attempts = {"count": 0}

        def failing_post(url: str, body: dict, **_: object) -> dict:
            attempts["count"] += 1
            raise FetchError("HTTP Error 500: Internal Server Error")

        with (
            patch.object(kis, "post_json", side_effect=failing_post),
            self.assertRaises(kis.KisError),
        ):
            kis.fetch_access_token(
                "https://base", "key", "secret", sleep=lambda _: None
            )
        self.assertEqual(attempts["count"], 1)


class DailyClosesTests(unittest.TestCase):
    def _run(
        self,
        responses: list[tuple[dict, dict]],
        *,
        start: date,
        bymd: str = "20261203",
    ) -> tuple[dict[str, float], list[tuple[str, str, dict]]]:
        gets: list[tuple[str, str, dict]] = []

        def fake_post(url: str, body: dict, **_: object) -> dict:
            return _TOKEN

        def fake_get(url: str, **kwargs: object) -> tuple[dict, dict]:
            gets.append((url, str(kwargs.get("headers")), dict(kwargs)))
            return responses.pop(0)

        with (
            patch.object(kis, "post_json", side_effect=fake_post),
            patch.object(kis, "get_json_headers", side_effect=fake_get),
        ):
            closes = kis.fetch_daily_closes(
                "https://base",
                "key",
                "secret",
                bymd=bymd,
                start=start,
                sleep=lambda _: None,
            )
        return closes, gets

    def test_walks_backwards_with_tr_cont_n(self) -> None:
        first = (
            {"rt_cd": "0", "output2": page(date(2026, 12, 3), 100)},
            {"tr_cont": "F"},  # continuation lives in the response header
        )
        second = (
            {"rt_cd": "0", "output2": page(date(2026, 8, 25), 30)},
            {},  # session exhausted; the boundary stop fires first here
        )

        closes, gets = self._run([first, second], start=date(2026, 7, 27))

        self.assertEqual(len(closes), 130)
        self.assertEqual(len(gets), 2)

        url0, _, kwargs0 = gets[0]
        for expected in ("EXCD=TSE", "SYMB=1489", "GUBN=0", "MODP=1", "BYMD=20261203"):
            self.assertIn(expected, url0)
        headers0 = kwargs0["headers"]
        self.assertIsInstance(headers0, dict)
        self.assertEqual(headers0["tr_cont"], "")
        self.assertEqual(headers0["tr_id"], kis.TR_ID)
        self.assertEqual(headers0["custtype"], "P")
        self.assertEqual(headers0["authorization"], "Bearer tok-123")

        url1, _, kwargs1 = gets[1]
        # oldest date of the first page becomes the next reference date
        self.assertIn("BYMD=20260826", url1)
        headers1 = kwargs1["headers"]
        self.assertIsInstance(headers1, dict)
        self.assertEqual(headers1["tr_cont"], "N")

    def test_stops_at_start_boundary(self) -> None:
        # Oldest date of the page (2026-08-26) is before the start boundary,
        # so no continuation is requested even though tr_cont says "F".
        first = (
            {"rt_cd": "0", "output2": page(date(2026, 12, 3), 100)},
            {"tr_cont": "F"},
        )

        closes, gets = self._run([first], start=date(2026, 11, 1))

        self.assertEqual(len(gets), 1)
        # Points before the start boundary are trimmed away.
        self.assertEqual(min(closes), "2026-11-01")
        self.assertEqual(max(closes), "2026-12-03")

    def test_reanchors_when_session_exhausted(self) -> None:
        # A continuous session ends without tr_cont after a partial page;
        # the walk must start a fresh session (tr_cont "") at the oldest
        # date collected and keep going.
        p1 = ({"rt_cd": "0", "output2": page(date(2026, 12, 3), 100)}, {"tr_cont": "F"})
        p2 = ({"rt_cd": "0", "output2": page(date(2026, 8, 25), 10)}, {})
        p3 = ({"rt_cd": "0", "output2": page(date(2026, 8, 16), 100)}, {"tr_cont": "F"})
        p4 = ({"rt_cd": "0", "output2": page(date(2026, 4, 17), 10)}, {"tr_cont": "F"})

        closes, gets = self._run([p1, p2, p3, p4], start=date(2026, 4, 10))

        self.assertEqual(len(gets), 4)
        self.assertEqual(gets[0][2]["headers"]["tr_cont"], "")
        self.assertEqual(gets[1][2]["headers"]["tr_cont"], "N")
        # request 3 re-anchors a fresh session at the oldest date of page 2
        oldest2 = date.fromisoformat(min(kis.parse_candles(p2[0]["output2"])))
        self.assertIn(f"BYMD={oldest2.strftime('%Y%m%d')}", gets[2][0])
        self.assertEqual(gets[2][2]["headers"]["tr_cont"], "")
        self.assertEqual(gets[3][2]["headers"]["tr_cont"], "N")

        # overlapping rows are deduplicated, window is trimmed to start
        self.assertEqual(min(closes), "2026-04-10")
        self.assertEqual(max(closes), "2026-12-03")

    def test_stops_when_reanchor_makes_no_progress(self) -> None:
        # At the start of the fund's history a fresh session returns the same
        # rows; the walk must stop instead of looping.
        rows = page(date(2026, 12, 3), 100)
        p1 = ({"rt_cd": "0", "output2": rows}, {})
        p2 = ({"rt_cd": "0", "output2": list(rows)}, {})

        closes, gets = self._run([p1, p2], start=date(2026, 1, 1))

        self.assertEqual(len(gets), 2)
        self.assertEqual(len(closes), 100)

    def test_empty_output_raises_when_nothing_collected(self) -> None:
        with (
            patch.object(kis, "post_json", return_value=_TOKEN),
            patch.object(
                kis,
                "get_json_headers",
                return_value=({"rt_cd": "0", "output2": []}, {}),
            ),
            self.assertRaises(kis.KisError),
        ):
            kis.fetch_daily_closes(
                "https://base",
                "key",
                "secret",
                bymd="20261203",
                start=date(2026, 7, 1),
                sleep=lambda _: None,
            )

    def test_error_rt_cd_raises(self) -> None:
        with (
            patch.object(kis, "post_json", return_value=_TOKEN),
            patch.object(
                kis,
                "get_json_headers",
                return_value=({"rt_cd": "02", "msg1": "rate limited"}, {}),
            ),
            self.assertRaises(kis.KisError) as ctx,
        ):
            kis.fetch_daily_closes(
                "https://base",
                "key",
                "secret",
                bymd="20261203",
                start=date(2026, 7, 1),
                sleep=lambda _: None,
            )
        self.assertIn("rate limited", str(ctx.exception))

    def test_failed_get_raises_kis_error(self) -> None:
        with (
            patch.object(kis, "post_json", return_value=_TOKEN),
            patch.object(kis, "get_json_headers", side_effect=FetchError("blocked")),
            self.assertRaises(kis.KisError),
        ):
            kis.fetch_daily_closes(
                "https://base",
                "key",
                "secret",
                bymd="20261203",
                start=date(2026, 7, 1),
                sleep=lambda _: None,
            )


class FetchEtf1489Tests(unittest.TestCase):
    def test_window_and_explicit_credentials(self) -> None:
        calls: list[tuple[str, str, str, dict]] = []

        def fake(base: str, key: str, secret: str, **kwargs: object) -> dict:
            calls.append((base, key, secret, dict(kwargs)))
            return {"2026-12-03": 3527.0}

        with patch.object(kis, "fetch_daily_closes", side_effect=fake):
            quotes = kis.fetch_etf1489(
                30,
                now=datetime(2026, 12, 4, 15, 0, tzinfo=UTC),
                base_url="https://base",
                app_key="key",
                app_secret="secret",
            )

        self.assertEqual(quotes, {"2026-12-03": 3527.0})
        self.assertEqual(len(calls), 1)
        base, key, secret, kwargs = calls[0]
        self.assertEqual((base, key, secret), ("https://base", "key", "secret"))
        self.assertEqual(kwargs["bymd"], "20261204")
        self.assertEqual(kwargs["start"], date(2026, 11, 4))

    def test_missing_config_raises(self) -> None:
        with patch.dict(os.environ, {"FINANCE_ENV": "/nonexistent/finance.env"}):
            os.environ.pop("KIS_BASE_URL", None)
            os.environ.pop("KIS_APP_KEY", None)
            os.environ.pop("KIS_APP_SECRET", None)
            with self.assertRaises(kis.KisError):
                kis.fetch_etf1489(10)


class FetchVtiTests(unittest.TestCase):
    def test_window_credentials_and_request_shape(self) -> None:
        calls: list[tuple[str, str, str, dict]] = []

        def fake(base: str, key: str, secret: str, **kwargs: object) -> dict:
            calls.append((base, key, secret, dict(kwargs)))
            return {"2026-12-03": 364.51}

        with patch.object(kis, "fetch_daily_closes", side_effect=fake):
            quotes = kis.fetch_vti(
                30,
                now=datetime(2026, 12, 4, 15, 0, tzinfo=UTC),
                base_url="https://base",
                app_key="key",
                app_secret="secret",
            )

        self.assertEqual(quotes, {"2026-12-03": 364.51})
        self.assertEqual(len(calls), 1)
        base, key, secret, kwargs = calls[0]
        self.assertEqual((base, key, secret), ("https://base", "key", "secret"))
        self.assertEqual(kwargs["excd"], kis.EXCD_ARCA)
        self.assertEqual(kwargs["symb"], kis.SYMBOL_VTI)
        # raw close, consistent with the pre-KIS Yahoo/Nasdaq history
        self.assertEqual(kwargs["modp"], kis.MODP_RAW)
        self.assertEqual(kwargs["bymd"], "20261204")
        self.assertEqual(kwargs["start"], date(2026, 11, 4))

    def test_missing_config_raises(self) -> None:
        with patch.dict(os.environ, {"FINANCE_ENV": "/nonexistent/finance.env"}):
            os.environ.pop("KIS_BASE_URL", None)
            os.environ.pop("KIS_APP_KEY", None)
            os.environ.pop("KIS_APP_SECRET", None)
            with self.assertRaises(kis.KisError):
                kis.fetch_vti(10)


if __name__ == "__main__":
    unittest.main()
