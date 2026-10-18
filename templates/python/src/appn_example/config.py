"""Application configuration, validated at startup.

Settings come from a YAML file (``config/config.yaml`` by default), with any
value overridable from the environment (§3.9, §9.1):

    APPN_EXAMPLE__UPSTREAM__TIMEOUT_SECONDS=60   ->  upstream.timeout_seconds

Secrets never live in the file. ``upstream.api_token`` is read from the
environment only (``APPN_EXAMPLE__UPSTREAM__API_TOKEN``), and a file that tries
to set it is rejected.

Invalid configuration raises :class:`ConfigurationError` before any work
begins, naming every offending key, rather than surfacing as a confusing
failure hours into a pipeline run (§3.7, §9.1).
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from pathlib import Path
from typing import Final, Literal
from urllib.parse import urlsplit

import yaml
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    ValidationError,
    field_validator,
)

from appn_example.errors import ConfigurationError

CONFIG_PATH_VARIABLE: Final = "APPN_EXAMPLE_CONFIG"
DEFAULT_CONFIG_PATH: Final = Path("config/config.yaml")
ENV_OVERRIDE_PREFIX: Final = "APPN_EXAMPLE__"
ENV_NESTING_DELIMITER: Final = "__"

DEFAULT_TIMEOUT_SECONDS: Final = 30.0
DEFAULT_PAGE_SIZE: Final = 100

# Keys that must come from the environment, never from a file in the repository.
_SECRET_KEYS: Final = frozenset({("upstream", "api_token")})
_LOOPBACK_HOSTS: Final = frozenset({"localhost", "127.0.0.1", "::1"})

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
LogFormat = Literal["json", "text"]


class _Section(BaseModel):
    # extra="forbid" turns a typo such as `timout_seconds` into a startup error
    # instead of a silently ignored key.
    model_config = ConfigDict(extra="forbid", frozen=True)


class AppSettings(_Section):
    """Settings for the application as a whole.

    Attributes:
        name: Service name, included in every log line.
        environment: Deployment environment.
        log_level: Root logger level.
        log_format: ``json`` for machines (the default), ``text`` for humans.
    """

    name: str = Field(min_length=1)
    environment: Literal["development", "test", "production"]
    log_level: LogLevel = "INFO"
    log_format: LogFormat = "json"

    @field_validator("log_level", mode="before")
    @classmethod
    def _normalise_log_level(cls, value: object) -> object:
        return value.upper() if isinstance(value, str) else value


class UpstreamSettings(_Section):
    """Settings for the upstream catalogue API.

    Attributes:
        endpoint: Base URL of the catalogue API.
        api_token: Bearer token. From the environment only; never logged.
        timeout_seconds: Per-request timeout.
        page_size: Records requested per page.
    """

    endpoint: str
    api_token: SecretStr = Field(min_length=1)
    timeout_seconds: float = Field(default=DEFAULT_TIMEOUT_SECONDS, gt=0)
    page_size: int = Field(default=DEFAULT_PAGE_SIZE, gt=0)

    @field_validator("endpoint")
    @classmethod
    def _require_tls(cls, value: str) -> str:
        # §3.9: TLS on all external endpoints. Plain HTTP is allowed only for
        # loopback, which is what local development and integration tests use.
        parts = urlsplit(value)
        if parts.scheme == "https" and parts.hostname:
            return value
        if parts.scheme == "http" and parts.hostname in _LOOPBACK_HOSTS:
            return value
        msg = "must use https (plain http is only allowed for localhost)"
        raise ValueError(msg)


class Settings(_Section):
    """Resolved application settings."""

    app: AppSettings
    upstream: UpstreamSettings


def load_settings(
    path: Path | None = None,
    env: Mapping[str, str] | None = None,
) -> Settings:
    """Build :class:`Settings` from a YAML file plus environment overrides.

    Args:
        path: Config file to read. Defaults to ``$APPN_EXAMPLE_CONFIG``, then
            ``config/config.yaml``.
        env: Environment mapping to read from. Defaults to ``os.environ``;
            passing an explicit mapping keeps tests free of global state.

    Returns:
        Validated settings.

    Raises:
        ConfigurationError: If the file is missing or malformed, or any value
            is missing or invalid. The message names every key at fault.
    """
    source_env = os.environ if env is None else env
    config_path = path or Path(
        source_env.get(CONFIG_PATH_VARIABLE, DEFAULT_CONFIG_PATH)
    )

    raw = _read_yaml(config_path)
    _reject_secrets_in_file(raw, config_path)
    merged = _apply_env_overrides(raw, source_env)

    try:
        return Settings.model_validate(merged)
    except ValidationError as exc:
        raise ConfigurationError(_describe(exc, config_path)) from exc


def _read_yaml(path: Path) -> dict[str, object]:
    """Load a YAML mapping, converting every failure to ConfigurationError."""
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        msg = f"config file not found: {path} (set {CONFIG_PATH_VARIABLE} or pass --config)"
        raise ConfigurationError(msg) from exc

    try:
        # safe_load only: a config file must never be able to construct objects.
        loaded = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        msg = f"{path} is not valid YAML: {exc}"
        raise ConfigurationError(msg) from exc

    if loaded is None:
        return {}
    if not isinstance(loaded, dict):
        msg = f"{path} must contain a mapping at the top level"
        raise ConfigurationError(msg)
    return loaded


def _reject_secrets_in_file(raw: Mapping[str, object], path: Path) -> None:
    """Fail if the file sets a key that must come from the environment (§3.9)."""
    for section, key in sorted(_SECRET_KEYS):
        values = raw.get(section)
        if isinstance(values, dict) and key in values:
            variable = _env_variable_for(section, key)
            msg = f"{section}.{key} must not be set in {path}; set {variable} instead"
            raise ConfigurationError(msg)


def _apply_env_overrides(
    raw: Mapping[str, object],
    env: Mapping[str, str],
) -> dict[str, object]:
    """Overlay ``APPN_EXAMPLE__SECTION__KEY`` variables onto the file contents."""
    merged: dict[str, object] = {
        key: dict(value) if isinstance(value, dict) else value
        for key, value in raw.items()
    }
    for variable, value in env.items():
        if not variable.startswith(ENV_OVERRIDE_PREFIX):
            continue
        path = (
            variable.removeprefix(ENV_OVERRIDE_PREFIX)
            .lower()
            .split(ENV_NESTING_DELIMITER)
        )
        _set_nested(merged, path, value)
    return merged


def _set_nested(target: dict[str, object], path: list[str], value: str) -> None:
    """Set ``target[path[0]][path[1]]... = value``, creating sections as needed."""
    *sections, leaf = path
    node = target
    for section in sections:
        child = node.get(section)
        if not isinstance(child, dict):
            child = {}
            node[section] = child
        node = child
    node[leaf] = value


def _env_variable_for(*path: str) -> str:
    """Return the environment variable that overrides a config key."""
    return ENV_OVERRIDE_PREFIX + ENV_NESTING_DELIMITER.join(
        part.upper() for part in path
    )


def _describe(exc: ValidationError, path: Path) -> str:
    """Summarise validation errors by key, without echoing the values.

    Pydantic's default message includes the input value, which for a
    misconfigured secret would put the secret in the logs (§3.7).
    """
    problems = []
    for error in exc.errors():
        location = tuple(str(part) for part in error["loc"])
        problem = f"{'.'.join(location)}: {error['msg']}"
        if location in _SECRET_KEYS:
            problem += f" (set {_env_variable_for(*location)})"
        problems.append(problem)
    return f"invalid configuration in {path} or environment: " + "; ".join(problems)
