"""Fetch daily ETF prices from Nasdaq's public quote API.

Yahoo's chart endpoint aggressively rate limits shared IPs, so the VTI series
falls back to Nasdaq's public historical data when Yahoo is unavailable. The
endpoint needs no API key but expects browser-like ``Origin`` and ``Referer``
headers.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from typing import Any
from urllib.parse import urlencode

from .net import FetchError, get_json

BASE = "https://api.nasdaq.com"
HISTORY_PATH = "/api/quote/VTI/historical"
SYMBOL = "VTI"
ASSET_CLASS = "etf"
MAX_LIMIT = 2000
HEADERS = {
    "Origin": "https://www.nasdaq.com",
    "Referer": "https://www.nasdaq.com/",
    "Accept": "application/json, text/plain, */*",
}


class NasdaqError(RuntimeError):
    """Raised when Nasdaq cannot be reached or returns unusable data."""


def _number(value: Any) -> float | None:
    if isinstance(value, str):
        value = value.replace("$", "").replace(",", "").strip()
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number) or number <= 0:
        return None
    return round(number, 4)


def parse_history(payload: Any) -> dict[str, float]:
    """Parse one Nasdaq historical-quote response into ``{iso-date: close}``.

    Nasdaq returns newest-first rows with ``MM/DD/YYYY`` dates, so the result is
    sorted by date for consistency with the other collectors.
    """

    try:
        rows = payload["data"]["tradesTable"]["rows"]
    except (KeyError, TypeError) as exc:
        raise NasdaqError("Nasdaq returned an unexpected history payload") from exc

    if not isinstance(rows, list):
        raise NasdaqError("Nasdaq returned an unexpected history payload")

    closes: dict[str, float] = {}
    for raw in rows:
        if not isinstance(raw, dict):
            continue

        close = _number(raw.get("close"))
        if close is None:
            continue

        try:
            day = datetime.strptime(str(raw.get("date") or ""), "%m/%d/%Y").date()
        except ValueError:
            continue

        closes[day.isoformat()] = close

    if not closes:
        raise NasdaqError("Nasdaq returned no usable VTI prices")

    return dict(sorted(closes.items()))


def fetch_vti(
    days: int = 1200,
    *,
    now: datetime | None = None,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
) -> dict[str, float]:
    """Fetch ``{date: USD close}`` for the last ``days`` from Nasdaq."""

    current = now or datetime.now(UTC)
    if current.tzinfo is None:
        current = current.replace(tzinfo=UTC)
    else:
        current = current.astimezone(UTC)

    end: date = current.date()
    start = end - timedelta(days=max(1, days))

    params = {
        "assetclass": ASSET_CLASS,
        "fromdate": start.isoformat(),
        "todate": end.isoformat(),
        "limit": str(MAX_LIMIT),
    }
    url = f"{BASE}{HISTORY_PATH}?{urlencode(params)}"
    try:
        payload = get_json(
            url,
            timeout=timeout,
            attempts=attempts,
            sleep=sleep,
            headers=HEADERS,
        )
    except FetchError as exc:
        raise NasdaqError(f"Nasdaq request failed: {exc}") from exc

    return parse_history(payload)


__all__ = [
    "ASSET_CLASS",
    "SYMBOL",
    "NasdaqError",
    "fetch_vti",
    "parse_history",
]
