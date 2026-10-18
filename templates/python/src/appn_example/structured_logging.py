"""Structured logging: one JSON object per line on stderr (§3.7).

Call :func:`configure_logging` once, at the entry point. Library modules only
ever do ``logger = logging.getLogger(__name__)`` and log as normal; anything
passed in ``extra=`` becomes a field in the JSON line:

    logger.info("Fetched page %d", page, extra={"record_count": 100})

Fields bound with :func:`log_context` (a run ID, say) are added to every line
logged inside the ``with`` block, which is how one run is traced through the
logs of a service handling several at once (§3.7).

Values under keys that look like credentials are replaced with ``[REDACTED]``.
That is a safety net, not a licence: never pass a secret to a logger (§3.7).
"""

from __future__ import annotations

import json
import logging
import re
import sys
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import UTC, datetime
from types import MappingProxyType
from typing import Final, TextIO

from appn_example.config import LogFormat

REDACTED: Final = "[REDACTED]"

# Handlers this module installs carry this name, so reconfiguring replaces them
# without disturbing handlers added by anything else (pytest's, for one).
_HANDLER_NAME: Final = "appn_example"

# Libraries that log every request at INFO. Their lines are noise at that level,
# and a request URL can carry identifiers that do not belong in logs (§3.7).
_CHATTY_LIBRARY_LOGGERS: Final = ("httpx", "httpcore")

_SENSITIVE_KEY_PATTERN: Final = re.compile(
    r"token|password|passwd|secret|authorization|api_?key|credential", re.IGNORECASE
)

# Attributes every LogRecord has. Anything else on a record came from `extra=`.
_STANDARD_RECORD_ATTRIBUTES: Final = frozenset(
    vars(logging.LogRecord("", logging.INFO, "", 0, "", None, None))
) | {"message", "asctime", "taskName"}

_context: ContextVar[Mapping[str, object]] = ContextVar(
    "log_context", default=MappingProxyType({})
)


@contextmanager
def log_context(**fields: object) -> Iterator[None]:
    """Add ``fields`` to every log line emitted inside the block.

    Args:
        **fields: Key-value pairs to attach, e.g. ``run_id=...``.

    Yields:
        Nothing; the fields are removed again when the block exits.
    """
    token = _context.set(MappingProxyType({**_context.get(), **fields}))
    try:
        yield
    finally:
        _context.reset(token)


def configure_logging(
    level: str = "INFO",
    log_format: LogFormat = "json",
    stream: TextIO | None = None,
) -> None:
    """Send log records to ``stream`` (stderr by default) in the given format.

    stdout is left for the program's actual output, so a CLI can be piped
    without log lines mixed into the data.

    Args:
        level: Root logger level name, e.g. ``"INFO"``.
        log_format: ``"json"`` for one JSON object per line, ``"text"`` for a
            human-readable line with the same fields.
        stream: Destination. Defaults to ``sys.stderr``.
    """
    handler = logging.StreamHandler(stream or sys.stderr)
    handler.set_name(_HANDLER_NAME)
    handler.setFormatter(JsonFormatter() if log_format == "json" else TextFormatter())

    root = logging.getLogger()
    remove_logging_handlers()
    root.addHandler(handler)
    root.setLevel(level)
    for name in _CHATTY_LIBRARY_LOGGERS:
        logging.getLogger(name).setLevel(logging.WARNING)


def remove_logging_handlers() -> None:
    """Remove the handlers :func:`configure_logging` installed."""
    root = logging.getLogger()
    for existing in [h for h in root.handlers if h.get_name() == _HANDLER_NAME]:
        root.removeHandler(existing)
        existing.close()


class JsonFormatter(logging.Formatter):
    """Render each record as a single-line JSON object."""

    def format(self, record: logging.LogRecord) -> str:
        """Return the JSON line for ``record``."""
        return json.dumps(_fields(self, record), default=str, ensure_ascii=False)


class TextFormatter(logging.Formatter):
    """Render each record as ``timestamp LEVEL logger message key=value ...``."""

    def format(self, record: logging.LogRecord) -> str:
        """Return the text line for ``record``."""
        fields = _fields(self, record)
        head = " ".join(
            str(fields.pop(key)) for key in ("timestamp", "level", "logger", "message")
        )
        exception = fields.pop("exception", None)
        tail = " ".join(f"{key}={value}" for key, value in fields.items())
        line = f"{head} {tail}" if tail else head
        return f"{line}\n{exception}" if exception else line


def _fields(
    formatter: logging.Formatter, record: logging.LogRecord
) -> dict[str, object]:
    """Collect the fields shared by both formats, with secrets redacted."""
    fields: dict[str, object] = {
        "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(
            timespec="milliseconds"
        ),
        "level": record.levelname,
        "logger": record.name,
        "message": record.getMessage(),
    }
    fields.update(_context.get())
    fields.update(
        (key, value)
        for key, value in vars(record).items()
        if key not in _STANDARD_RECORD_ATTRIBUTES
    )
    if record.exc_info:
        fields["exception"] = formatter.formatException(record.exc_info)
    return {key: _redact(key, value) for key, value in fields.items()}


def _redact(key: str, value: object) -> object:
    """Replace the value of a credential-like key, recursing into mappings."""
    if _SENSITIVE_KEY_PATTERN.search(key):
        return REDACTED
    if isinstance(value, Mapping):
        return {str(k): _redact(str(k), v) for k, v in value.items()}
    return value
