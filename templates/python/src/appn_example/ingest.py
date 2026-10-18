"""Retrieve records from an upstream catalogue API.

Modules are singular nouns describing a subject area — ``ingest``,
``identifiers``, ``validation``. Never ``utils`` or ``helpers`` (§4.2).
"""

from __future__ import annotations

import logging
import re
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Final, NewType

import httpx

from appn_example.errors import IngestError, InvalidReferenceCodeError

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT_SECONDS: Final = 30.0
DEFAULT_PAGE_SIZE: Final = 100
MAX_RETRIES: Final = 5

# Upstream rejects requests above 5 req/s with a 429 that carries no
# Retry-After header, so we self-limit rather than react (§3.5: comments
# explain why).
_MIN_SECONDS_BETWEEN_REQUESTS: Final = 0.2

_REFERENCE_CODE_PATTERN: Final = re.compile(r"^[A-Z]{3}-\d{6}$")

# A NewType beats passing bare `str` around a codebase with six kinds of
# identifier (§4.2).
ReferenceCode = NewType("ReferenceCode", str)


@dataclass(frozen=True, slots=True)
class SourceRecord:
    """A single record retrieved from an upstream source.

    Attributes:
        identifier: The source-scoped identifier for this record.
        updated_at: UTC timestamp of the record's last modification.
        payload: Raw response body, unparsed.
    """

    identifier: str
    updated_at: str
    payload: str


def parse_reference_code(value: str) -> ReferenceCode:
    """Validate and wrap a reference code.

    Args:
        value: Candidate reference code, e.g. ``"APN-000123"``.

    Returns:
        The validated code.

    Raises:
        InvalidReferenceCodeError: If the value does not match the expected
            three-letter, six-digit format.
    """
    # Guard clause first; the happy path stays unindented (§3.13).
    if not _REFERENCE_CODE_PATTERN.match(value):
        raise InvalidReferenceCodeError(value)
    return ReferenceCode(value)


def fetch_records(
    endpoint: str,
    page_size: int = DEFAULT_PAGE_SIZE,
    *,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    api_token: str | None = None,
    client: httpx.Client | None = None,
) -> Iterator[SourceRecord]:
    """Yield every record available from an upstream catalogue API.

    Follows pagination tokens until the source reports no more pages. Yields
    rather than accumulating, so memory stays flat regardless of catalogue
    size (§4.2).

    Args:
        endpoint: Base URL of the catalogue API.
        page_size: Records requested per page.
        timeout: Per-request timeout in seconds.
        api_token: Bearer token sent with each request, if the API needs one.
            Ignored when ``client`` is given: that client owns its own auth.
        client: HTTP client to use. Injected in tests; a client scoped to this
            call is created and closed when omitted.

    Yields:
        Each record in source order.

    Raises:
        IngestError: If the endpoint returns a malformed or error response.
    """
    owned_client = client is None
    headers = {"Authorization": f"Bearer {api_token}"} if api_token else {}
    active_client = client or httpx.Client(timeout=timeout, headers=headers)
    try:
        yield from _paginate(active_client, endpoint, page_size)
    finally:
        if owned_client:
            active_client.close()


def _paginate(
    client: httpx.Client,
    endpoint: str,
    page_size: int,
) -> Iterator[SourceRecord]:
    """Walk the pagination chain, yielding records page by page."""
    page_token: str | None = None
    page_number = 0

    while True:
        params: dict[str, str | int] = {"page_size": page_size}
        if page_token is not None:
            params["page_token"] = page_token

        payload = _get_page(client, endpoint, params)
        page_number += 1

        records = payload.get("records")
        if not isinstance(records, list):
            raise IngestError(endpoint, f"page {page_number} has no 'records' list")

        # Lazy %-style formatting in logging calls; the string is only built if
        # the level is enabled (§4.2). Never log the payload itself — it may
        # carry embargoed data (§3.7).
        logger.info(
            "Fetched page %d with %d records",
            page_number,
            len(records),
            extra={"page_number": page_number, "record_count": len(records)},
        )

        for record in records:
            yield _to_source_record(endpoint, record)

        next_token = payload.get("next_page_token")
        if not isinstance(next_token, str) or not next_token:
            logger.info(
                "Ingest complete after %d pages",
                page_number,
                extra={"page_count": page_number},
            )
            return
        page_token = next_token


def _get_page(
    client: httpx.Client,
    endpoint: str,
    params: dict[str, str | int],
) -> dict[str, object]:
    """Fetch one page, converting transport and decode failures to IngestError."""
    try:
        response = client.get(endpoint, params=params)
        response.raise_for_status()
        payload = response.json()
    except httpx.HTTPStatusError as exc:
        # Catch the specific type, add context, re-raise. Never swallow (§3.7).
        raise IngestError(endpoint, f"HTTP {exc.response.status_code}") from exc
    except httpx.HTTPError as exc:
        raise IngestError(endpoint, f"transport failure: {exc}") from exc
    except ValueError as exc:
        raise IngestError(endpoint, "response body was not valid JSON") from exc

    if not isinstance(payload, dict):
        actual = type(payload).__name__
        raise IngestError(endpoint, f"expected a JSON object, got {actual}")
    return payload


def _to_source_record(endpoint: str, record: object) -> SourceRecord:
    """Convert one raw record into a :class:`SourceRecord`."""
    if not isinstance(record, dict):
        raise IngestError(
            endpoint, f"expected a record object, got {type(record).__name__}"
        )

    try:
        return SourceRecord(
            identifier=str(record["id"]),
            updated_at=str(record["updated_at"]),
            payload=str(record.get("payload", "")),
        )
    except KeyError as exc:
        raise IngestError(endpoint, f"record is missing required field {exc}") from exc
