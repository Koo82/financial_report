"""Fetch daily Bitcoin/USD prices from Binance.US.

Binance.US is used instead of Binance.com for two practical reasons: it quotes
an actual ``BTCUSD`` pair (not USDT), and Binance.com is often blocked from
US-based GitHub Actions runners. The public kline endpoint needs no API key and
returns at most 1000 daily candles per request.
"""

from __future__ import annotations

import math
import time
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any
from urllib.parse import urlencode

from .net import FetchError, get_json

BASE = "https://api.binance.us"
KLINES_PATH = "/api/v3/klines"
SYMBOL = "BTCUSD"
INTERVAL = "1d"
MAX_LIMIT = 1000
DAY_MS = 86_400_000


class BinanceError(RuntimeError):
    """Raised when Binance.US cannot be reached or returns unusable data."""


def _number(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number) or number <= 0:
        return None
    return round(number, 4)


def parse_klines(rows: Any) -> dict[str, float]:
    """Parse one Binance.US kline response into ``{iso-date: close}``."""

    if not isinstance(rows, list):
        raise BinanceError("Binance.US returned an unexpected kline payload")

    closes: dict[str, float] = {}
    for raw in rows:
        if not isinstance(raw, list) or len(raw) < 5:
            continue

        close = _number(raw[4])
        if close is None:
            continue

        try:
            opened = int(raw[0])
            moment = datetime.fromtimestamp(opened / 1000, UTC)
        except (TypeError, ValueError, OSError, OverflowError):
            continue

        closes[moment.date().isoformat()] = close

    if not closes:
        raise BinanceError("Binance.US returned no usable BTC prices")

    return closes


def fetch_btc_usd(
    days: int = 1200,
    *,
    now: datetime | None = None,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
) -> dict[str, float]:
    """Fetch ``{date: USD price}`` for the last ``days`` from Binance.US."""

    current = now or datetime.now(UTC)
    if current.tzinfo is None:
        current = current.replace(tzinfo=UTC)
    else:
        current = current.astimezone(UTC)

    start_ms = int((current - timedelta(days=max(1, days))).timestamp() * 1000)
    pause = sleep or time.sleep
    closes: dict[str, float] = {}

    while True:
        params = {
            "symbol": SYMBOL,
            "interval": INTERVAL,
            "limit": str(MAX_LIMIT),
            "startTime": str(start_ms),
        }
        url = f"{BASE}{KLINES_PATH}?{urlencode(params)}"
        try:
            payload = get_json(
                url,
                timeout=timeout,
                attempts=attempts,
                sleep=sleep,
            )
        except FetchError as exc:
            raise BinanceError(f"Binance.US request failed: {exc}") from exc

        if not isinstance(payload, list):
            raise BinanceError("Binance.US returned an unexpected kline payload")
        if not payload:
            break

        page = parse_klines(payload)
        closes.update(page)
        if len(payload) < MAX_LIMIT:
            break

        try:
            next_start = int(payload[-1][0]) + DAY_MS
        except (TypeError, ValueError, IndexError):
            break
        if next_start <= start_ms:
            break

        start_ms = next_start
        pause(0.15)

    if not closes:
        raise BinanceError("Binance.US returned no usable BTC prices")

    return closes


__all__ = [
    "INTERVAL",
    "MAX_LIMIT",
    "SYMBOL",
    "BinanceError",
    "fetch_btc_usd",
    "parse_klines",
]
