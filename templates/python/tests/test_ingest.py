"""Tests for :mod:`appn_example.ingest`.

Test names describe the scenario and the expected outcome — not
``test_ingest_2`` (§3.6). Each test follows Arrange-Act-Assert with visible
separation.
"""

from __future__ import annotations

import httpx
import pytest

from appn_example.errors import IngestError, InvalidReferenceCodeError
from appn_example.ingest import fetch_records, parse_reference_code

ENDPOINT = "https://catalogue.invalid/api/v1/records"


def test_fetch_records_follows_page_token(
    stub_catalogue_endpoint: httpx.Client,
) -> None:
    # Arrange — the stub serves two pages linked by next_page_token.

    # Act
    records = list(fetch_records(ENDPOINT, client=stub_catalogue_endpoint))

    # Assert
    assert [record.identifier for record in records] == [
        "APN-000001",
        "APN-000002",
        "APN-000003",
    ]


def test_fetch_records_yields_lazily(stub_catalogue_endpoint: httpx.Client) -> None:
    # Arrange
    stream = fetch_records(ENDPOINT, client=stub_catalogue_endpoint)

    # Act — take one record only.
    first = next(stream)

    # Assert — the generator did not have to exhaust the catalogue first.
    assert first.identifier == "APN-000001"


def test_fetch_records_raises_ingest_error_on_http_error() -> None:
    # Arrange
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="upstream unavailable")

    client = httpx.Client(transport=httpx.MockTransport(handler))

    # Act / Assert
    with pytest.raises(IngestError, match="HTTP 503"):
        list(fetch_records(ENDPOINT, client=client))


def test_fetch_records_raises_ingest_error_on_malformed_page() -> None:
    # Arrange — a 200 response whose body is the wrong shape is still a failure.
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"unexpected": "shape"})

    client = httpx.Client(transport=httpx.MockTransport(handler))

    # Act / Assert
    with pytest.raises(IngestError, match="no 'records' list"):
        list(fetch_records(ENDPOINT, client=client))


@pytest.mark.parametrize("value", ["APN-000123", "XYZ-999999"])
def test_parse_reference_code_accepts_valid_codes(value: str) -> None:
    assert parse_reference_code(value) == value


@pytest.mark.parametrize(
    "value",
    ["apn-000123", "APN-123", "APN-0001234", " APN-000123", "APN000123", ""],
)
def test_parse_reference_code_rejects_malformed_codes(value: str) -> None:
    with pytest.raises(InvalidReferenceCodeError):
        parse_reference_code(value)
