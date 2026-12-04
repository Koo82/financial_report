"""Fallback source: European Central Bank reference rates via Frankfurter."""

from __future__ import annotations

import json
import math
import time
from collections.abc import Callable, Mapping
from datetime import date, timedelta
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .store import Point

BASE_URL = "https://api.frankfurter.dev/v1"
USER_AGENT = "financial-report/0.1 (+https://github.com/)"

# ICE US Dollar Index: 50.14348112 × EURUSD^-0.576 × USDJPY^0.136 × ...
# Frankfurter reports units per USD, so the inverse EUR/GBP quotes turn the
# negative exponents into positive ones: EUR^0.576 and GBP^0.119.
DXY_CONSTANT = 50.14348112
DXY_SYMBOLS = ("EUR", "JPY", "GBP", "CAD", "SEK", "CHF")
DXY_WEIGHTS = {
    "EUR": 0.576,
    "JPY": 0.136,
    "GBP": 0.119,
    "CAD": 0.091,
    "SEK": 0.042,
    "CHF": 0.036,
}


class FrankfurterError(RuntimeError):
    """Raised when Frankfurter cannot be reached or returns unusable data."""


def _get_json(
    path: str,
    params: Mapping[str, str],
    *,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
) -> dict[str, Any]:
    query = urlencode(params)
    url = f"{BASE_URL}{path}?{query}" if query else f"{BASE_URL}{path}"
    wait = sleep or time.sleep
    last_error: Exception | None = None

    for attempt in range(attempts):
        try:
            request = Request(
                url,
                headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            )
            with urlopen(request, timeout=timeout) as response:
                payload = json.load(response)
            if isinstance(payload, dict):
                return payload
            last_error = FrankfurterError("unexpected response shape")
        except (OSError, ValueError) as exc:
            last_error = exc

        if attempt < attempts - 1:
            wait(2.0)

    raise FrankfurterError(f"Frankfurter request failed: {last_error}")


def _cross_rates(row: Mapping[str, Any]) -> tuple[float, float, float] | None:
    """Turn ``KRW -> USD/JPY`` rates into ``USD/KRW``, ``100 JPY/KRW``, ``USD/JPY``."""

    try:
        usd_per_krw = float(row["USD"])
        jpy_per_krw = float(row["JPY"])
    except KeyError, TypeError, ValueError:
        return None

    if not all(
        math.isfinite(value) and value > 0 for value in (usd_per_krw, jpy_per_krw)
    ):
        return None

    return (
        round(1 / usd_per_krw, 4),
        round(100 / jpy_per_krw, 4),
        round(jpy_per_krw / usd_per_krw, 4),
    )


def parse_payload(payload: Mapping[str, Any]) -> list[Point]:
    """Handle both the ``/latest`` and date-range response shapes."""

    rates = payload.get("rates")
    if not isinstance(rates, Mapping):
        raise FrankfurterError("Frankfurter payload has no rates")

    rows: list[tuple[str, Mapping[str, Any]]] = []
    if "date" in payload and isinstance(rates.get("USD"), (int, float)):
        rows.append((str(payload["date"]), rates))
    else:
        for day, row in rates.items():
            if isinstance(row, Mapping):
                rows.append((str(day), row))

    points: list[Point] = []
    for day, row in rows:
        try:
            date.fromisoformat(day)
        except ValueError:
            continue
        converted = _cross_rates(row)
        if converted is None:
            continue
        points.append(Point(day, converted[0], converted[1], converted[2]))

    if not points:
        raise FrankfurterError("Frankfurter returned no usable rates")

    return sorted(points, key=lambda point: point.date)


def compute_dxy(row: Mapping[str, Any]) -> float | None:
    """Rebuild the ICE US Dollar Index from USD-based FX rates.

    ``row`` must hold units of each currency per US dollar, which is what
    Frankfurter returns for ``base=USD``.
    """

    index = DXY_CONSTANT
    for code, weight in DXY_WEIGHTS.items():
        try:
            rate = float(row[code])
        except (KeyError, TypeError, ValueError):
            return None
        if not math.isfinite(rate) or rate <= 0:
            return None
        index *= rate**weight
    return round(index, 4)


def parse_dxy_payload(payload: Mapping[str, Any]) -> dict[str, float]:
    """Parse a Frankfurter response into ``{date: DXY}``, sorted oldest-first."""

    rates = payload.get("rates")
    if not isinstance(rates, Mapping):
        raise FrankfurterError("Frankfurter payload has no rates")

    rows: list[tuple[str, Mapping[str, Any]]] = []
    if "date" in payload and isinstance(rates.get("EUR"), (int, float)):
        rows.append((str(payload["date"]), rates))
    else:
        for day, row in rates.items():
            if isinstance(row, Mapping):
                rows.append((str(day), row))

    series: dict[str, float] = {}
    for day, row in rows:
        try:
            date.fromisoformat(day)
        except ValueError:
            continue
        value = compute_dxy(row)
        if value is not None:
            series[day] = value

    if not series:
        raise FrankfurterError("Frankfurter returned no usable dollar index values")

    return dict(sorted(series.items()))


def fetch_dxy(
    days: int = 1200,
    *,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
) -> dict[str, float]:
    """Compute ``{date: DXY}`` from ECB reference rates for the last ``days``."""

    end = date.today()
    start = end - timedelta(days=days)
    payload = _get_json(
        f"/{start.isoformat()}..{end.isoformat()}",
        {"base": "USD", "symbols": ",".join(DXY_SYMBOLS)},
        timeout=timeout,
        attempts=attempts,
        sleep=sleep,
    )
    return parse_dxy_payload(payload)


def fetch_points(
    start: str | None = None,
    end: str | None = None,
    *,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
) -> list[Point]:
    if start is None:
        payload = _get_json(
            "/latest",
            {"base": "KRW", "symbols": "USD,JPY"},
            timeout=timeout,
            attempts=attempts,
            sleep=sleep,
        )
    else:
        last_day = end or date.today().isoformat()
        payload = _get_json(
            f"/{start}..{last_day}",
            {"base": "KRW", "symbols": "USD,JPY"},
            timeout=timeout,
            attempts=attempts,
            sleep=sleep,
        )

    return parse_payload(payload)


def default_start(days: int) -> str:
    return (date.today() - timedelta(days=days)).isoformat()
