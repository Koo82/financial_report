"""Fetch overseas ETF prices via the KIS (Korea Investment) Open API.

Currently used for two series:

- 1489, the NEXT FUNDS Nikkei 225 High Dividend Yield Stock 50 Index ETF
  — a Tokyo Stock Exchange fund quoted in JPY (listed 2017-02-10).
- VTI, the Vanguard Total Stock Market ETF — a NYSE Arca fund quoted in
  USD. It replaced the retired Yahoo (HTTP 429) and Nasdaq (blocked)
  fetchers as the sole source for the ``vti`` series.

KIS serves its overseas daily bars through the overseas-stock
endpoint ``HHDFS76240000``, which pages *backwards* from a single reference
date (``BYMD``) instead of a date range: when the response ``tr_cont``
*header* is ``M`` or ``F`` another page exists, and the oldest received
date is sent back as the next ``BYMD`` with ``tr_cont="N"``. A continuous
query session can end before the requested window is complete (observed at
roughly 800 rows), so the walk recovers by re-anchoring a fresh session at
the oldest date collected.

Configuration is resolved in this order: process environment variables
(``KIS_BASE_URL``, ``KIS_APP_KEY``, ``KIS_APP_SECRET``), then the local
``~/.secrets/finance.env`` file (its path can be overridden with
``FINANCE_ENV`` for tests), then the built-in production base URL.
"""

from __future__ import annotations

import math
import os
import sys
import time
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

from .net import FetchError, get_json_headers, post_json

DEFAULT_BASE = "https://openapi.koreainvestment.com"
DEFAULT_ENV_FILE = "~/.secrets/finance.env"
TOKEN_PATH = "/oauth2/tokenP"
DAILY_PATH = "/uapi/overseas-price/v1/quotations/dailyprice"
TR_ID = "HHDFS76240000"

# NEXT FUNDS Nikkei 225 High Dividend Yield Stock 50 (TSE 1489).
EXCD_TSE = "TSE"
SYMBOL_1489 = "1489"
# Vanguard Total Stock Market ETF (NYSE Arca). KIS labels the Arca
# listing "AMS" — "NYS" (plain NYSE) returns no rows for VTI.
EXCD_ARCA = "AMS"
SYMBOL_VTI = "VTI"
GUBN_DAILY = "0"
# Adjusted price. The overseas API uses 1 = adjusted — the opposite of the
# domestic API (where 0 = adjusted). Keep it an explicit constant.
MODP_ADJUSTED = "1"
# Raw close, matching how the retired Yahoo/Nasdaq sources priced VTI.
MODP_RAW = "0"

MAX_PAGES = 60
PAGE_PAUSE_SECONDS = 0.35
# KIS limits how often new tokens may be issued (roughly one per minute);
# a 403 on the token endpoint means "try again later".
TOKEN_RETRY_DELAY_SECONDS = 65.0


class KisError(RuntimeError):
    """Raised when KIS cannot be reached or returns unusable data."""


def env_file_path() -> Path:
    """Path of the local config file (``FINANCE_ENV`` overrides the default)."""

    raw = os.environ.get("FINANCE_ENV") or DEFAULT_ENV_FILE
    return Path(raw).expanduser()


def _env_file_values() -> dict[str, str]:
    """Read ``KEY=VALUE`` pairs from the local config file.

    A deliberately tiny parser for a user-maintained file: blank lines and
    ``#`` comments are skipped, and surrounding quotes on the value are
    stripped. It intentionally does not implement the full dotenv syntax.
    """

    path = env_file_path()
    if not path.is_file():
        return {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return {}

    values: dict[str, str] = {}
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        if key and value:
            values[key] = value
    return values


def get_base_url() -> str:
    value = (
        os.environ.get("KIS_BASE_URL")
        or _env_file_values().get("KIS_BASE_URL")
        or DEFAULT_BASE
    )
    return value.rstrip("/")


def _required(name: str) -> str:
    value = os.environ.get(name) or _env_file_values().get(name)
    if not value:
        raise KisError(
            f"{name} is not set: export it or add it to {env_file_path()}"
        )
    return value


def get_app_key() -> str:
    return _required("KIS_APP_KEY")


def get_app_secret() -> str:
    return _required("KIS_APP_SECRET")


def _number(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number) or number <= 0:
        return None
    return round(number, 4)


def _day(xymd: Any) -> date | None:
    text = str(xymd or "")
    if len(text) != 8 or not text.isdigit():
        return None
    try:
        return date(int(text[:4]), int(text[4:6]), int(text[6:8]))
    except ValueError:
        return None


def parse_candles(rows: Any) -> dict[str, float]:
    """Parse one ``output2`` page into ``{iso-date: close}``.

    An empty page is a legitimate end-of-history condition for the
    continuous query, so this returns ``{}`` instead of raising for it;
    a structurally wrong payload still raises.
    """

    if not isinstance(rows, list):
        raise KisError("KIS returned an unexpected candle payload")

    closes: dict[str, float] = {}
    for raw in rows:
        if not isinstance(raw, dict):
            continue

        close = _number(raw.get("clos"))
        if close is None:
            continue

        day = _day(raw.get("xymd"))
        if day is None:
            continue

        closes[day.isoformat()] = close

    return closes


def fetch_access_token(
    base_url: str,
    app_key: str,
    app_secret: str,
    *,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
) -> str:
    """Request a client-credentials access token from KIS.

    On a 403 (token-issuance rate limit) waits a minute and retries once.
    """

    body = {
        "grant_type": "client_credentials",
        "appkey": app_key,
        "appsecret": app_secret,
    }
    pause = sleep or time.sleep

    def request_token() -> Any:
        return post_json(
            f"{base_url}{TOKEN_PATH}",
            body,
            headers={"appkey": app_key},
            timeout=timeout,
            attempts=attempts,
            sleep=sleep,
        )

    try:
        payload = request_token()
    except FetchError as exc:
        if "403" not in str(exc):
            raise KisError(f"KIS token request failed: {exc}") from exc
        pause(TOKEN_RETRY_DELAY_SECONDS)
        try:
            payload = request_token()
        except FetchError as retry_exc:
            raise KisError(f"KIS token request failed: {retry_exc}") from retry_exc

    if not isinstance(payload, dict):
        raise KisError("KIS returned an unexpected token payload")

    token = payload.get("access_token")
    if not isinstance(token, str) or not token:
        raise KisError(
            f"KIS token response has no access_token: "
            f"{payload.get('msg1') or payload}"
        )
    return token


def fetch_daily_closes(
    base_url: str,
    app_key: str,
    app_secret: str,
    *,
    excd: str = EXCD_TSE,
    symb: str = SYMBOL_1489,
    bymd: str,
    start: date,
    modp: str = MODP_ADJUSTED,
    max_pages: int = MAX_PAGES,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
) -> dict[str, float]:
    """Walk the continuous query backwards from ``bymd`` down to ``start``.

    Returns ``{iso-date: close}`` covering the trading days in
    ``[start, bymd]``.
    """

    token = fetch_access_token(
        base_url,
        app_key,
        app_secret,
        timeout=timeout,
        attempts=attempts,
        sleep=sleep,
    )

    pause = sleep or time.sleep
    closes: dict[str, float] = {}
    current_bymd = bymd
    tr_cont = ""
    pages = 0
    oldest_seen: date | None = None
    prev_oldest: date | None = None

    while pages < max_pages:
        pages += 1
        params = {
            "AUTH": "",
            "EXCD": excd,
            "SYMB": symb,
            "GUBN": GUBN_DAILY,
            "BYMD": current_bymd,
            "MODP": modp,
            "KEYB": "",
        }
        headers = {
            "appkey": app_key,
            "appsecret": app_secret,
            "authorization": f"Bearer {token}",
            "tr_id": TR_ID,
            "custtype": "P",
            "tr_cont": tr_cont,
        }
        url = f"{base_url}{DAILY_PATH}?{urlencode(params)}"

        try:
            payload, response_headers = get_json_headers(
                url,
                headers=headers,
                timeout=timeout,
                attempts=attempts,
                sleep=sleep,
            )
        except FetchError as exc:
            raise KisError(f"KIS daily-price request failed: {exc}") from exc

        if not isinstance(payload, dict):
            raise KisError("KIS returned an unexpected daily-price payload")

        rt_cd = payload.get("rt_cd")
        if rt_cd not in (None, "0"):
            raise KisError(
                f"KIS error {rt_cd}: {payload.get('msg1') or 'unknown error'}"
            )

        page = parse_candles(payload.get("output2"))
        if not page:
            break

        closes.update(page)
        oldest = date.fromisoformat(min(page))
        if oldest_seen is None or oldest < oldest_seen:
            oldest_seen = oldest

        if oldest <= start:
            break

        # A re-anchored session must move the window backwards; without new
        # older rows we are at the start of the fund's history.
        if prev_oldest is not None and oldest >= prev_oldest:
            break
        prev_oldest = oldest

        # KIS reports continuation in the tr_cont RESPONSE header, not the
        # JSON body: "M" or "F" means the session has another page. Without
        # it the current session is exhausted, so start a fresh session at
        # the oldest date collected.
        next_cont = str(response_headers.get("tr_cont") or "")
        tr_cont = "N" if next_cont in ("M", "F") else ""

        current_bymd = oldest.strftime("%Y%m%d")
        pause(PAGE_PAUSE_SECONDS)

    if not closes:
        raise KisError("KIS returned no usable daily prices")

    if oldest_seen is not None and oldest_seen > start and pages >= max_pages:
        print(
            f"warning: KIS hit the {max_pages}-page cap before reaching "
            f"{start.isoformat()}; the requested window may be truncated",
            file=sys.stderr,
        )

    # The API returns full pages regardless of the requested window, so
    # trim back to [start, bymd] to match the other fetchers' semantics.
    floor = start.isoformat()
    return {day: close for day, close in closes.items() if day >= floor}


def fetch_vti(
    days: int = 1200,
    *,
    now: datetime | None = None,
    base_url: str | None = None,
    app_key: str | None = None,
    app_secret: str | None = None,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
) -> dict[str, float]:
    """Fetch ``{date: USD close}`` for VTI over ``days``.

    Raw (unadjusted) closes keep the series consistent with the history
    previously collected from Yahoo and Nasdaq. ``now`` defaults to the
    current UTC date; the newest completed US session is always on or
    before that, so no timezone shift is needed.
    """

    moment = now or datetime.now(UTC)
    end = moment.date()
    start = end - timedelta(days=max(1, days))

    return fetch_daily_closes(
        base_url or get_base_url(),
        app_key or get_app_key(),
        app_secret or get_app_secret(),
        excd=EXCD_ARCA,
        symb=SYMBOL_VTI,
        modp=MODP_RAW,
        bymd=end.strftime("%Y%m%d"),
        start=start,
        timeout=timeout,
        attempts=attempts,
        sleep=sleep,
    )


def fetch_etf1489(
    days: int = 1200,
    *,
    now: datetime | None = None,
    base_url: str | None = None,
    app_key: str | None = None,
    app_secret: str | None = None,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
) -> dict[str, float]:
    """Fetch ``{date: JPY close, adjusted}`` for TSE 1489 over ``days``.

    ``now`` defaults to the current UTC date; the newest completed Tokyo
    session is always on or before the UTC calendar date, so no timezone
    shift is needed.
    """

    moment = now or datetime.now(UTC)
    end = moment.date()
    start = end - timedelta(days=max(1, days))

    return fetch_daily_closes(
        base_url or get_base_url(),
        app_key or get_app_key(),
        app_secret or get_app_secret(),
        bymd=end.strftime("%Y%m%d"),
        start=start,
        timeout=timeout,
        attempts=attempts,
        sleep=sleep,
    )


__all__ = [
    "DEFAULT_BASE",
    "EXCD_ARCA",
    "EXCD_TSE",
    "MODP_ADJUSTED",
    "MODP_RAW",
    "SYMBOL_1489",
    "SYMBOL_VTI",
    "TR_ID",
    "KisError",
    "env_file_path",
    "fetch_access_token",
    "fetch_daily_closes",
    "fetch_etf1489",
    "fetch_vti",
    "get_app_key",
    "get_app_secret",
    "get_base_url",
    "parse_candles",
]
