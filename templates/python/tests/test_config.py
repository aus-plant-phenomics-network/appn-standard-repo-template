"""Tests for :mod:`appn_example.config`."""

from __future__ import annotations

from pathlib import Path

import pytest

from appn_example.config import DEFAULT_TIMEOUT_SECONDS, load_settings
from appn_example.errors import ConfigurationError

TOKEN_VARIABLE = "APPN_EXAMPLE__UPSTREAM__API_TOKEN"


def test_load_settings_reads_file_and_secret_from_environment(
    config_file: Path, secret_environment: dict[str, str]
) -> None:
    # Act
    settings = load_settings(config_file, secret_environment)

    # Assert
    assert settings.upstream.endpoint == "https://catalogue.invalid/api/v1/records"
    assert settings.upstream.timeout_seconds == DEFAULT_TIMEOUT_SECONDS
    assert (
        settings.upstream.api_token.get_secret_value()
        == secret_environment[TOKEN_VARIABLE]
    )
    assert settings.app.log_format == "json"


def test_load_settings_reads_path_from_environment_variable(
    config_file: Path, secret_environment: dict[str, str]
) -> None:
    # Arrange
    env = {**secret_environment, "APPN_EXAMPLE_CONFIG": str(config_file)}

    # Act
    settings = load_settings(env=env)

    # Assert
    assert settings.app.environment == "test"


def test_environment_overrides_file_values(
    config_file: Path, secret_environment: dict[str, str]
) -> None:
    # Arrange — environment values are strings; validation converts them.
    env = {
        **secret_environment,
        "APPN_EXAMPLE__UPSTREAM__TIMEOUT_SECONDS": "60",
        "APPN_EXAMPLE__APP__LOG_LEVEL": "debug",
    }

    # Act
    settings = load_settings(config_file, env)

    # Assert
    assert settings.upstream.timeout_seconds == pytest.approx(60.0)
    assert settings.app.log_level == "DEBUG"


def test_secret_never_appears_in_repr(
    config_file: Path, secret_environment: dict[str, str]
) -> None:
    # Act
    settings = load_settings(config_file, secret_environment)

    # Assert — a settings object that ends up in a log must not leak the token.
    assert secret_environment[TOKEN_VARIABLE] not in repr(settings)


def test_missing_token_names_the_variable_to_set(config_file: Path) -> None:
    # Act / Assert — the message names the key and how to fix it (§3.7).
    with pytest.raises(
        ConfigurationError,
        match=r"upstream\.api_token.*APPN_EXAMPLE__UPSTREAM__API_TOKEN",
    ):
        load_settings(config_file, {})


def test_token_in_config_file_is_rejected(
    config_file: Path, secret_environment: dict[str, str]
) -> None:
    # Arrange
    config_file.write_text(
        config_file.read_text(encoding="utf-8") + '  api_token: "oops"\n',
        encoding="utf-8",
    )

    # Act / Assert — secrets come from the environment only (§3.9).
    with pytest.raises(ConfigurationError, match="must not be set in"):
        load_settings(config_file, secret_environment)


def test_unknown_key_is_rejected(
    config_file: Path, secret_environment: dict[str, str]
) -> None:
    # Arrange — a typo must fail loudly, not be silently ignored.
    env = {**secret_environment, "APPN_EXAMPLE__UPSTREAM__TIMOUT_SECONDS": "60"}

    # Act / Assert
    with pytest.raises(ConfigurationError, match=r"upstream\.timout_seconds"):
        load_settings(config_file, env)


@pytest.mark.parametrize(
    "endpoint",
    ["http://catalogue.invalid/api/v1", "ftp://catalogue.invalid", "not a url"],
)
def test_non_tls_endpoint_is_rejected(
    config_file: Path, secret_environment: dict[str, str], endpoint: str
) -> None:
    # Arrange
    env = {**secret_environment, "APPN_EXAMPLE__UPSTREAM__ENDPOINT": endpoint}

    # Act / Assert
    with pytest.raises(ConfigurationError, match="must use https"):
        load_settings(config_file, env)


def test_plain_http_is_allowed_for_localhost(
    config_file: Path, secret_environment: dict[str, str]
) -> None:
    # Arrange
    env = {
        **secret_environment,
        "APPN_EXAMPLE__UPSTREAM__ENDPOINT": "http://127.0.0.1:8080",
    }

    # Act
    settings = load_settings(config_file, env)

    # Assert
    assert settings.upstream.endpoint == "http://127.0.0.1:8080"


def test_non_numeric_timeout_is_rejected(
    config_file: Path, secret_environment: dict[str, str]
) -> None:
    # Arrange
    env = {**secret_environment, "APPN_EXAMPLE__UPSTREAM__TIMEOUT_SECONDS": "thirty"}

    # Act / Assert
    with pytest.raises(ConfigurationError, match=r"upstream\.timeout_seconds"):
        load_settings(config_file, env)


def test_missing_file_is_reported(tmp_path: Path) -> None:
    with pytest.raises(ConfigurationError, match="config file not found"):
        load_settings(tmp_path / "absent.yaml", {})


def test_malformed_yaml_is_reported(tmp_path: Path) -> None:
    # Arrange
    path = tmp_path / "config.yaml"
    path.write_text("app: [unclosed", encoding="utf-8")

    # Act / Assert
    with pytest.raises(ConfigurationError, match="not valid YAML"):
        load_settings(path, {})


def test_validation_errors_do_not_echo_values(config_file: Path) -> None:
    # Arrange — a bad value in a field next to a secret must not be printed back.
    env = {"APPN_EXAMPLE__UPSTREAM__PAGE_SIZE": "sensitive-looking-value"}

    # Act
    with pytest.raises(ConfigurationError) as caught:
        load_settings(config_file, env)

    # Assert
    assert "sensitive-looking-value" not in str(caught.value)
