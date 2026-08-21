"""Tests for :mod:`appn_example.config`."""

from __future__ import annotations

import pytest

from appn_example.config import DEFAULT_TIMEOUT_SECONDS, load_settings
from appn_example.errors import ConfigurationError


def test_load_settings_reads_a_complete_environment(valid_environment: dict[str, str]) -> None:
    # Act
    settings = load_settings(valid_environment)

    # Assert
    assert settings.endpoint == "https://catalogue.invalid/api/v1"
    assert settings.timeout_seconds == DEFAULT_TIMEOUT_SECONDS


def test_load_settings_rejects_missing_endpoint(valid_environment: dict[str, str]) -> None:
    # Arrange
    del valid_environment["APPN_EXAMPLE_ENDPOINT"]

    # Act / Assert — the message names the offending key (§3.7).
    with pytest.raises(ConfigurationError, match="APPN_EXAMPLE_ENDPOINT"):
        load_settings(valid_environment)


def test_load_settings_rejects_plaintext_http_endpoint(valid_environment: dict[str, str]) -> None:
    # Arrange
    valid_environment["APPN_EXAMPLE_ENDPOINT"] = "http://catalogue.invalid/api/v1"

    # Act / Assert
    with pytest.raises(ConfigurationError, match="must use https"):
        load_settings(valid_environment)


def test_load_settings_rejects_non_numeric_timeout(valid_environment: dict[str, str]) -> None:
    # Arrange
    valid_environment["APPN_EXAMPLE_TIMEOUT_SECONDS"] = "thirty"

    # Act / Assert
    with pytest.raises(ConfigurationError, match="must be a number"):
        load_settings(valid_environment)
