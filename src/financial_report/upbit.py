"""Fetch daily Bitcoin prices from Upbit's public API.

Upbit is the Korean reference market: ``KRW-BTC`` is the price of one bitcoin
in Korean won. The public candle endpoint needs no API key and returns at most
200 daily candles per request, so longer windows are paged with ``to``.
"""

from __future__ import annotations

import math
import time
from collections.abc import Callable
from datetime import date
from typing import Any
from urllib.parse import urlencode

from .net import FetchError, get_json

BASE = "https://api.upbit.com"
CANDLE_PATH = "/v1/candles/days"
MARKET = "KRW-BTC"
MAX_COUNT = 200


class UpbitError(RuntimeError):
    """Raised when Upbit cannot be reached or returns unusable data."""


def _number(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number) or number <= 0:
        return None
    return round(number, 4)


def parse_candles(rows: Any) -> dict[str, float]:
    """Parse one Upbit daily-candle response into ``{iso-date: close}``."""

    if not isinstance(rows, list):
        raise UpbitError("Upbit returned an unexpected candle payload")

    closes: dict[str, float] = {}
    for raw in rows:
        if not isinstance(raw, dict):
            continue

        close = _number(raw.get("trade_price"))
        if close is None:
            continue

        try:
            day = date.fromisoformat(
                str(raw.get("candle_date_time_utc") or "")[:10]
            )
        except ValueError:
            continue

        closes[day.isoformat()] = close

    if not closes:
        raise UpbitError("Upbit returned no usable BTC prices")

    return closes


def fetch_btc_krw(
    days: int = 1200,
    *,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
) -> dict[str, float]:
    """Fetch ``{date: KRW price}`` for the last ``days`` from Upbit."""

    remaining = max(1, days)
    pause = sleep or time.sleep
    cursor: str | None = None
    closes: dict[str, float] = {}

    while remaining > 0:
        count = min(MAX_COUNT, remaining)
        params = {"market": MARKET, "count": str(count)}
        if cursor:
            params["to"] = cursor

        url = f"{BASE}{CANDLE_PATH}?{urlencode(params)}"
        try:
            payload = get_json(
                url,
                timeout=timeout,
                attempts=attempts,
                sleep=sleep,
            )
        except FetchError as exc:
            raise UpbitError(f"Upbit request failed: {exc}") from exc

        if not isinstance(payload, list):
            raise UpbitError("Upbit returned an unexpected candle payload")
        if not payload:
            break

        page = parse_candles(payload)
        closes.update(page)
        if len(payload) < count:
            break

        cursor = f"{min(page)}T00:00:00Z"
        remaining -= len(payload)
        if remaining > 0:
            pause(0.15)

    if not closes:
        raise UpbitError("Upbit returned no usable BTC prices")

    return closes


__all__ = [
    "MARKET",
    "MAX_COUNT",
    "UpbitError",
    "fetch_btc_krw",
    "parse_candles",
]
