"""Application configuration, validated at startup.

Configuration comes from the environment (§3.9). Invalid configuration raises
:class:`ConfigurationError` before any work begins, naming the offending key,
rather than surfacing as a confusing failure hours into a pipeline run (§3.7,
§9.1).
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final

from appn_example.errors import ConfigurationError

DEFAULT_TIMEOUT_SECONDS: Final = 30.0
DEFAULT_PAGE_SIZE: Final = 100
DEFAULT_LOG_LEVEL: Final = "INFO"

_VALID_LOG_LEVELS: Final = frozenset({"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"})


@dataclass(frozen=True, slots=True)
class Settings:
    """Resolved application settings.

    Attributes:
        endpoint: Base URL of the upstream catalogue API.
        api_token: Bearer token for the upstream API. Never logged.
        timeout_seconds: Per-request timeout.
        page_size: Records requested per page.
        log_level: Root logger level.
    """

    endpoint: str
    api_token: str
    timeout_seconds: float
    page_size: int
    log_level: str


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Build :class:`Settings` from the environment, failing fast on bad input.

    Args:
        env: Environment mapping to read from. Defaults to ``os.environ``;
            passing an explicit mapping keeps tests free of global state.

    Returns:
        Validated settings.

    Raises:
        ConfigurationError: If a required key is missing or a value cannot be
            parsed. The message names the key at fault.
    """
    source = os.environ if env is None else env

    endpoint = source.get("APPN_EXAMPLE_ENDPOINT", "").strip()
    if not endpoint:
        msg = "APPN_EXAMPLE_ENDPOINT is required and must not be empty"
        raise ConfigurationError(msg)
    if not endpoint.startswith("https://"):
        # §3.9: TLS on all external endpoints, no "temporary" exceptions.
        msg = f"APPN_EXAMPLE_ENDPOINT must use https, got: {endpoint}"
        raise ConfigurationError(msg)

    api_token = source.get("APPN_EXAMPLE_API_TOKEN", "").strip()
    if not api_token:
        msg = "APPN_EXAMPLE_API_TOKEN is required"
        raise ConfigurationError(msg)

    log_level = source.get("LOG_LEVEL", DEFAULT_LOG_LEVEL).upper()
    if log_level not in _VALID_LOG_LEVELS:
        msg = f"LOG_LEVEL must be one of {sorted(_VALID_LOG_LEVELS)}, got: {log_level}"
        raise ConfigurationError(msg)

    return Settings(
        endpoint=endpoint,
        api_token=api_token,
        timeout_seconds=_read_float(
            source, "APPN_EXAMPLE_TIMEOUT_SECONDS", DEFAULT_TIMEOUT_SECONDS
        ),
        page_size=_read_int(source, "APPN_EXAMPLE_PAGE_SIZE", DEFAULT_PAGE_SIZE),
        log_level=log_level,
    )


def _read_float(env: Mapping[str, str], key: str, default: float) -> float:
    """Parse a positive float from the environment, or return the default."""
    raw = env.get(key)
    if raw is None or not raw.strip():
        return default
    try:
        value = float(raw)
    except ValueError as exc:
        msg = f"{key} must be a number, got: {raw!r}"
        raise ConfigurationError(msg) from exc
    if value <= 0:
        msg = f"{key} must be positive, got: {value}"
        raise ConfigurationError(msg)
    return value


def _read_int(env: Mapping[str, str], key: str, default: int) -> int:
    """Parse a positive integer from the environment, or return the default."""
    raw = env.get(key)
    if raw is None or not raw.strip():
        return default
    try:
        value = int(raw)
    except ValueError as exc:
        msg = f"{key} must be an integer, got: {raw!r}"
        raise ConfigurationError(msg) from exc
    if value <= 0:
        msg = f"{key} must be positive, got: {value}"
        raise ConfigurationError(msg)
    return value
