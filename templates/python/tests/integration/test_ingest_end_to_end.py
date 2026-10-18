"""End-to-end ingest against a real HTTP server.

Integration tests cross a real boundary (§3.6). Here that is a socket: a stub
catalogue runs on localhost in a background thread, and the CLI talks to it with
its real HTTP client, real config loading and real logging. Nothing is mocked.

Marked ``integration`` so ``pytest -m "not integration"`` skips them and CI
runs them in their own job.
"""

from __future__ import annotations

import json
import threading
from collections.abc import Iterator
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest
from typer.testing import CliRunner

from appn_example import cli

pytestmark = pytest.mark.integration

API_TOKEN = "integration-token-not-a-real-credential"

PAGES: dict[str | None, dict[str, object]] = {
    None: {
        "records": [
            {"id": "APN-000001", "updated_at": "2026-01-05T00:00:00Z"},
            {"id": "APN-000002", "updated_at": "2026-01-06T00:00:00Z"},
        ],
        "next_page_token": "page-2",
    },
    "page-2": {
        "records": [{"id": "APN-000003", "updated_at": "2026-01-07T00:00:00Z"}],
        "next_page_token": None,
    },
}


class _CatalogueHandler(BaseHTTPRequestHandler):
    """Serves PAGES, and 401s any request without the expected bearer token."""

    def do_GET(self) -> None:
        """Serve one page of the catalogue."""
        if self.headers.get("Authorization") != f"Bearer {API_TOKEN}":
            self._send(HTTPStatus.UNAUTHORIZED, {"error": "missing or wrong token"})
            return
        token = parse_qs(urlsplit(self.path).query).get("page_token", [None])[0]
        self._send(HTTPStatus.OK, PAGES[token])

    def _send(self, status: HTTPStatus, body: object) -> None:
        encoded = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A002
        """Silence the default per-request stderr line."""


@pytest.fixture
def catalogue_url() -> Iterator[str]:
    """Run the stub catalogue on a free localhost port for one test."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), _CatalogueHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        host, port = server.server_address[:2]
        yield f"http://{host!s}:{port}/records"
    finally:
        server.shutdown()
        server.server_close()


def test_ingest_fetches_every_page_and_logs_json(
    config_file: Path, catalogue_url: str, tmp_path: Path
) -> None:
    # Arrange
    output = tmp_path / "records.tsv"
    env = {
        "APPN_EXAMPLE__UPSTREAM__API_TOKEN": API_TOKEN,
        "APPN_EXAMPLE__UPSTREAM__ENDPOINT": catalogue_url,
    }

    # Act
    result = CliRunner().invoke(
        cli.app, ["--config", str(config_file), "--output", str(output)], env=env
    )

    # Assert — the data
    assert result.exit_code == 0, result.output
    assert [line.split("\t")[0] for line in output.read_text().splitlines()] == [
        "APN-000001",
        "APN-000002",
        "APN-000003",
    ]

    # Assert — the logs: JSON on stderr, one run_id throughout, no token.
    log_lines = [json.loads(line) for line in result.stderr.splitlines()]
    assert [entry["message"] for entry in log_lines] == [
        "Ingest started",
        "Fetched page 1 with 2 records",
        "Fetched page 2 with 1 records",
        "Ingest complete after 2 pages",
        "Ingest finished",
    ]
    assert len({entry["run_id"] for entry in log_lines}) == 1
    assert API_TOKEN not in result.stderr


def test_ingest_fails_cleanly_when_the_token_is_rejected(
    config_file: Path, catalogue_url: str, tmp_path: Path
) -> None:
    # Arrange
    env = {
        "APPN_EXAMPLE__UPSTREAM__API_TOKEN": "wrong-token",
        "APPN_EXAMPLE__UPSTREAM__ENDPOINT": catalogue_url,
    }

    # Act
    result = CliRunner().invoke(
        cli.app,
        ["--config", str(config_file), "--output", str(tmp_path / "out.tsv")],
        env=env,
    )

    # Assert
    assert result.exit_code == cli.EXIT_RUNTIME_ERROR
    assert "HTTP 401" in result.stderr
