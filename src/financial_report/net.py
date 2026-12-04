"""Small HTTP helpers shared by the market-data collectors."""

from __future__ import annotations

import json
import time
from collections.abc import Callable, Mapping
from http.client import HTTPException
from typing import Any
from urllib.request import Request, urlopen

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0 Safari/537.36"
)


class FetchError(RuntimeError):
    """Raised when a remote source cannot be read."""


def _request(
    url: str,
    *,
    data: bytes | None = None,
    method: str | None = None,
    headers: Mapping[str, str] | None = None,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
) -> tuple[str, dict[str, str]]:
    """Run one HTTP request with retries; return (text, response headers).

    Response header names are lower-cased; some brokers (KIS) put paging
    state such as ``tr_cont`` in headers rather than the JSON body.
    """

    pause = sleep or time.sleep
    last: Exception | None = None

    for attempt in range(attempts):
        request = Request(
            url,
            data=data,
            method=method,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "*/*",
                **dict(headers or {}),
            },
        )
        try:
            with urlopen(request, timeout=timeout) as response:
                charset = response.headers.get_content_charset() or "utf-8"
                text = response.read().decode(charset, errors="replace")
                response_headers = {
                    name.lower(): value
                    for name, value in response.headers.items()
                }
        except (OSError, HTTPException) as exc:
            last = exc
        else:
            if text.strip():
                return text, response_headers
            last = FetchError(f"empty response from {url}")

        if attempt + 1 < attempts:
            pause(1.5 * (attempt + 1))

    raise FetchError(f"could not fetch {url}: {last}") from last


def get_text(
    url: str,
    *,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
    headers: Mapping[str, str] | None = None,
) -> str:
    """Read a URL as text, retrying transient failures with backoff."""

    text, _ = _request(
        url,
        headers=headers,
        timeout=timeout,
        attempts=attempts,
        sleep=sleep,
    )
    return text


def get_json_headers(
    url: str,
    *,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
    headers: Mapping[str, str] | None = None,
) -> tuple[Any, dict[str, str]]:
    """GET a URL and return ``(JSON payload, response headers)``."""

    text, response_headers = _request(
        url,
        headers=headers,
        timeout=timeout,
        attempts=attempts,
        sleep=sleep,
    )
    try:
        return json.loads(text), response_headers
    except json.JSONDecodeError as exc:
        raise FetchError(f"invalid JSON from {url}: {exc}") from exc


def post_json(
    url: str,
    body: Any,
    *,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
    headers: Mapping[str, str] | None = None,
) -> Any:
    """POST a JSON body and decode the JSON response, with retries."""

    data = json.dumps(body).encode("utf-8")
    text, _ = _request(
        url,
        data=data,
        method="POST",
        headers={
            "Content-Type": "application/json; charset=utf-8",
            **dict(headers or {}),
        },
        timeout=timeout,
        attempts=attempts,
        sleep=sleep,
    )
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise FetchError(f"invalid JSON from {url}: {exc}") from exc


def get_json(
    url: str,
    *,
    timeout: float = 20.0,
    attempts: int = 2,
    sleep: Callable[[float], None] | None = None,
    headers: Mapping[str, str] | None = None,
) -> Any:
    payload, _ = get_json_headers(
        url,
        timeout=timeout,
        attempts=attempts,
        sleep=sleep,
        headers=headers,
    )
    return payload
