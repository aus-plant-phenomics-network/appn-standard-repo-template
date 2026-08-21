"""Shared pytest fixtures.

Fixtures are named for what they provide (``stub_catalogue_endpoint``,
``sample_measurement``), never ``fixture1`` (§4.2).
"""

from __future__ import annotations

from collections.abc import Iterator

import httpx
import pytest


@pytest.fixture
def valid_environment() -> dict[str, str]:
    """A complete, valid environment mapping for :func:`load_settings`."""
    return {
        "APPN_EXAMPLE_ENDPOINT": "https://catalogue.invalid/api/v1",
        "APPN_EXAMPLE_API_TOKEN": "test-token-not-a-real-credential",
        "LOG_LEVEL": "INFO",
    }


@pytest.fixture
def stub_catalogue_endpoint() -> Iterator[httpx.Client]:
    """A client backed by a two-page in-memory catalogue.

    Tests must not reach the network (§3.6), so the transport is stubbed rather
    than the function under test being mocked — the real request-building and
    response-parsing code still runs.
    """
    pages = {
        None: {
            "records": [
                {"id": "APN-000001", "updated_at": "2026-01-05T00:00:00Z", "payload": "a"},
                {"id": "APN-000002", "updated_at": "2026-01-06T00:00:00Z", "payload": "b"},
            ],
            "next_page_token": "page-2",
        },
        "page-2": {
            "records": [
                {"id": "APN-000003", "updated_at": "2026-01-07T00:00:00Z", "payload": "c"},
            ],
            "next_page_token": None,
        },
    }

    def handler(request: httpx.Request) -> httpx.Response:
        token = request.url.params.get("page_token")
        return httpx.Response(200, json=pages[token])

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        yield client
