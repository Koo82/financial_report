"""Fetch and store Treasury yields, futures, the dollar index, BTC, and VTI."""
# VTI comes from the KIS Open API (the retired Yahoo/Nasdaq fetchers kept
# failing with 429s and blocks from shared datacenter IPs).

from __future__ import annotations

import json
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from . import (
    binance,
    eastmoney,
    frankfurter,
    kis,
    sina,
    store,
    timeseries,
    treasury,
    upbit,
    yahoo,
)

BOOTSTRAP_DAYS = 1200
INCREMENTAL_DAYS = 14

Source = tuple[str, Callable[[], list[timeseries.SeriesPoint]]]


@dataclass(frozen=True, slots=True)
class Group:
    name: str
    filename: str
    kind: str
    series: tuple[str, ...]


GROUPS = {
    "yields": Group(
        name="yields",
        filename="yields.json",
        kind="yields",
        series=("us2y", "us5y", "us10y", "us30y"),
    ),
    "futures": Group(
        name="futures",
        filename="futures.json",
        kind="futures",
        series=("gold", "wti", "brent"),
    ),
    "dollar": Group(
        name="dollar",
        filename="dollar.json",
        kind="dollar",
        series=("dxy",),
    ),
    "crypto": Group(
        name="crypto",
        filename="crypto.json",
        kind="crypto",
        series=("btc_krw", "btc_usd"),
    ),
    "stocks": Group(
        name="stocks",
        filename="stocks.json",
        kind="stocks",
        series=("vti",),
    ),
    "etf1489": Group(
        name="etf1489",
        filename="etf1489.json",
        kind="stocks",
        series=("etf1489",),
    ),
}


def _dxy_points(days: int) -> list[timeseries.SeriesPoint]:
    quotes = yahoo.fetch_dxy(days=days)
    return [
        timeseries.SeriesPoint(day, {"dxy": value})
        for day, value in sorted(quotes.items())
    ]


def _dxy_points_frankfurter(days: int) -> list[timeseries.SeriesPoint]:
    quotes = frankfurter.fetch_dxy(days=days)
    return [
        timeseries.SeriesPoint(day, {"dxy": value})
        for day, value in sorted(quotes.items())
    ]


def _crypto_points(days: int) -> list[timeseries.SeriesPoint]:
    """Merge Upbit KRW and Binance.US USD quotes by date.

    The two venues trade on slightly different schedules, so a date may carry
    only one of the two prices. Keeping partial rows lets the other series keep
    updating when one exchange is unavailable.
    """

    merged: dict[str, dict[str, float]] = {}
    errors: list[str] = []
    sources = (
        ("upbit", "btc_krw", lambda: upbit.fetch_btc_krw(days=days)),
        ("binance-us", "btc_usd", lambda: binance.fetch_btc_usd(days=days)),
    )

    for source_name, key, fetch in sources:
        try:
            quotes = fetch()
        except Exception as exc:  # noqa: BLE001 - source failures are expected
            errors.append(f"{source_name}: {exc}")
            print(
                f"warning: crypto source {source_name} failed: {exc}",
                file=sys.stderr,
            )
            continue

        for day, value in quotes.items():
            merged.setdefault(day, {})[key] = value

    if not merged:
        detail = "; ".join(errors) if errors else "no quotes"
        raise RuntimeError(f"all crypto sources failed: {detail}")

    return [
        timeseries.SeriesPoint(day, values)
        for day, values in sorted(merged.items())
    ]


def _vti_points_kis(days: int) -> list[timeseries.SeriesPoint]:
    """VTI via the KIS Open API.

    The former Yahoo (HTTP 429 from shared IPs) and Nasdaq (blocked
    datacenter traffic) sources were retired in December 2026; KIS is
    now the sole VTI source, using credentials the 1489 fetch already
    requires.
    """

    quotes = kis.fetch_vti(days=days)
    return [
        timeseries.SeriesPoint(day, {"vti": value})
        for day, value in sorted(quotes.items())
    ]


def _etf1489_points(days: int) -> list[timeseries.SeriesPoint]:
    """TSE 1489 (NEXT FUNDS Nikkei 225 High Dividend Yield Stock 50), JPY."""

    quotes = kis.fetch_etf1489(days=days)
    return [
        timeseries.SeriesPoint(day, {"etf1489": value})
        for day, value in sorted(quotes.items())
    ]


def build_sources(name: str, days: int) -> list[Source]:
    if name == "yields":
        return [("treasury", lambda: treasury.fetch_points(days=days))]
    if name == "futures":
        return [
            ("sina", lambda: sina.fetch_points(days=days)),
            ("eastmoney", lambda: eastmoney.fetch_points(days=days)),
        ]
    if name == "dollar":
        return [
            ("yahoo", lambda: _dxy_points(days)),
            ("frankfurter+dxy", lambda: _dxy_points_frankfurter(days)),
        ]
    if name == "crypto":
        return [
            (
                "upbit+binance-us",
                lambda: _crypto_points(days),
            )
        ]
    if name == "stocks":
        return [("kis", lambda: _vti_points_kis(days))]
    if name == "etf1489":
        return [("kis", lambda: _etf1489_points(days))]
    raise KeyError(name)


def run_fetch_markets(
    data_dir: str | Path,
    groups: Sequence[str] = (
        "yields",
        "futures",
        "dollar",
        "crypto",
        "stocks",
        "etf1489",
    ),
    *,
    days: int | None = None,
    skip_if_fresh: int = 0,
    force: bool = False,
    dry_run: bool = False,
    now: datetime | None = None,
    sources_by_group: Mapping[str, Sequence[Source]] | None = None,
) -> int:
    """Update each requested group independently.

    A failed group keeps its previous file, so one broken source cannot
    erase history for the others.
    """

    directory = Path(data_dir)
    failures: list[str] = []

    for name in groups:
        group = GROUPS[name]
        path = directory / group.filename

        try:
            existing = timeseries.load(path)
        except store.StoreError as exc:
            print(f"error: {exc}", file=sys.stderr)
            failures.append(f"{name}: {exc}")
            continue

        has_history = bool(existing and existing.get("points"))
        window = days or (INCREMENTAL_DAYS if has_history else BOOTSTRAP_DAYS)

        if existing and skip_if_fresh > 0 and not force:
            age = store.age_minutes(existing, now)
            if age is not None and age < skip_if_fresh:
                print(
                    f"{name}: data is {age:.0f} min old; "
                    "skipping fetch (use --force to override)"
                )
                continue

        if sources_by_group is None:
            candidates = build_sources(name, window)
        else:
            candidates = list(sources_by_group.get(name, ()))

        for source_name, fetch in candidates:
            try:
                points = fetch()
            except Exception as exc:  # noqa: BLE001 - source failures are expected
                print(
                    f"warning: {name} source {source_name} failed: {exc}",
                    file=sys.stderr,
                )
                continue

            if not points:
                print(
                    f"warning: {name} source {source_name} returned no points",
                    file=sys.stderr,
                )
                continue

            try:
                payload = timeseries.merge(
                    existing,
                    points,
                    source_name,
                    group.series,
                    kind=group.kind,
                    updated_at=now,
                )
            except store.StoreError as exc:
                print(
                    f"warning: {name} source {source_name} produced "
                    f"invalid data: {exc}",
                    file=sys.stderr,
                )
                continue

            if dry_run:
                print(json.dumps(payload, ensure_ascii=False, indent=2))
                break

            try:
                timeseries.save(path, payload)
            except OSError as exc:
                failures.append(f"{name}: could not save {path}: {exc}")
                print(f"error: could not save {path}: {exc}", file=sys.stderr)
                break

            print(timeseries.summary(payload))
            print(f"saved {path}")
            break
        else:
            failures.append(f"{name}: all sources failed")
            print(f"error: all {name} sources failed", file=sys.stderr)

    if not failures:
        return 0

    print("error: some market series could not be updated", file=sys.stderr)
    for failure in failures:
        print(f"  - {failure}", file=sys.stderr)
    return 1


__all__ = [
    "BOOTSTRAP_DAYS",
    "GROUPS",
    "INCREMENTAL_DAYS",
    "Group",
    "Source",
    "build_sources",
    "run_fetch_markets",
]
