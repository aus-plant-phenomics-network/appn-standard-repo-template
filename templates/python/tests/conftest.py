"""Shared pytest fixtures.

Fixtures are named for what they provide (``stub_catalogue_endpoint``,
``sample_measurement``), never ``fixture1`` (§4.2).
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import httpx
import pytest

from appn_example.structured_logging import remove_logging_handlers

TEST_API_TOKEN = "test-token-not-a-real-credential"

VALID_CONFIG_YAML = """\
app:
  name: "appn-example"
  environment: "test"
  log_level: "INFO"
  log_format: "json"
upstream:
  endpoint: "https://catalogue.invalid/api/v1/records"
  timeout_seconds: 30
  page_size: 100
"""


@pytest.fixture(autouse=True)
def _reset_logging() -> Iterator[None]:
    """Remove handlers a test installed, so none outlives its output stream."""
    yield
    remove_logging_handlers()


@pytest.fixture
def config_file(tmp_path: Path) -> Path:
    """A complete, valid config file for :func:`load_settings`."""
    path = tmp_path / "config.yaml"
    path.write_text(VALID_CONFIG_YAML, encoding="utf-8")
    return path


@pytest.fixture
def secret_environment() -> dict[str, str]:
    """The environment that supplies the secrets the config file must not."""
    return {"APPN_EXAMPLE__UPSTREAM__API_TOKEN": TEST_API_TOKEN}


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
                {
                    "id": "APN-000001",
                    "updated_at": "2026-01-05T00:00:00Z",
                    "payload": "a",
                },
                {
                    "id": "APN-000002",
                    "updated_at": "2026-01-06T00:00:00Z",
                    "payload": "b",
                },
            ],
            "next_page_token": "page-2",
        },
        "page-2": {
            "records": [
                {
                    "id": "APN-000003",
                    "updated_at": "2026-01-07T00:00:00Z",
                    "payload": "c",
                },
            ],
            "next_page_token": None,
        },
    }

    def handler(request: httpx.Request) -> httpx.Response:
        token = request.url.params.get("page_token")
        return httpx.Response(200, json=pages[token])

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        yield client
