"""Tests for :mod:`appn_example.structured_logging`."""

from __future__ import annotations

import io
import json
import logging

import pytest

from appn_example.structured_logging import REDACTED, configure_logging, log_context

logger = logging.getLogger("appn_example.tests")


def _json_lines(stream: io.StringIO) -> list[dict[str, object]]:
    return [json.loads(line) for line in stream.getvalue().splitlines()]


def test_json_is_the_default_format() -> None:
    # Arrange
    stream = io.StringIO()
    configure_logging(stream=stream)

    # Act
    logger.info("Fetched page %d", 3)

    # Assert
    [entry] = _json_lines(stream)
    assert entry["message"] == "Fetched page 3"
    assert entry["level"] == "INFO"
    assert entry["logger"] == "appn_example.tests"
    assert str(entry["timestamp"]).endswith("+00:00")


def test_extra_fields_become_json_fields() -> None:
    # Arrange
    stream = io.StringIO()
    configure_logging(stream=stream)

    # Act
    logger.info("Fetched page", extra={"record_count": 100})

    # Assert
    [entry] = _json_lines(stream)
    assert entry["record_count"] == 100


def test_context_fields_are_added_inside_the_block_only() -> None:
    # Arrange
    stream = io.StringIO()
    configure_logging(stream=stream)

    # Act
    with log_context(run_id="run-1"):
        logger.info("inside")
    logger.info("outside")

    # Assert
    inside, outside = _json_lines(stream)
    assert inside["run_id"] == "run-1"
    assert "run_id" not in outside


@pytest.mark.parametrize("key", ["api_token", "password", "Authorization", "apiKey"])
def test_credential_like_fields_are_redacted(key: str) -> None:
    # Arrange
    stream = io.StringIO()
    configure_logging(stream=stream)

    # Act
    logger.info("request sent", extra={key: "real-secret-value"})

    # Assert — §3.7: never log credentials, even by accident.
    assert "real-secret-value" not in stream.getvalue()
    [entry] = _json_lines(stream)
    assert entry[key] == REDACTED


def test_nested_credentials_are_redacted() -> None:
    # Arrange
    stream = io.StringIO()
    configure_logging(stream=stream)

    # Act
    logger.info("request sent", extra={"headers": {"Authorization": "Bearer abc"}})

    # Assert
    assert "Bearer abc" not in stream.getvalue()


def test_exceptions_are_included_as_a_field() -> None:
    # Arrange
    stream = io.StringIO()
    configure_logging(stream=stream)

    # Act
    try:
        raise RuntimeError("boom")  # noqa: TRY301 — raising to log it below
    except RuntimeError:
        logger.exception("Ingest failed")

    # Assert
    [entry] = _json_lines(stream)
    assert "RuntimeError: boom" in str(entry["exception"])


def test_text_format_is_one_readable_line() -> None:
    # Arrange
    stream = io.StringIO()
    configure_logging(log_format="text", stream=stream)

    # Act
    logger.warning("Slow page", extra={"page_number": 2})

    # Assert
    line = stream.getvalue().strip()
    assert "WARNING appn_example.tests Slow page page_number=2" in line


def test_level_filters_lower_records() -> None:
    # Arrange
    stream = io.StringIO()
    configure_logging(level="WARNING", stream=stream)

    # Act
    logger.info("hidden")

    # Assert
    assert stream.getvalue() == ""
