"""Exception hierarchy for this package.

Every exception raised by this package inherits from :class:`APPNError`, so a
caller can catch everything this package produces with one ``except`` clause
without resorting to a bare catch-all (§3.7, §4.2).

Exception names end in ``Error`` and name the failure, not the module that
raised it (§4.2).
"""

from __future__ import annotations


class APPNError(Exception):
    """Base class for every error raised by this package."""


class ConfigurationError(APPNError):
    """Configuration is missing, malformed, or internally inconsistent.

    Raised at startup rather than at first use, so a misconfigured deployment
    fails immediately and visibly (§3.7).
    """


class IngestError(APPNError):
    """An upstream source returned a malformed or error response."""

    def __init__(self, endpoint: str, reason: str) -> None:
        """Record which endpoint failed and why.

        Args:
            endpoint: The URL that produced the failure.
            reason: Human-readable description of what was wrong.
        """
        self.endpoint = endpoint
        self.reason = reason
        super().__init__(f"Ingest from {endpoint} failed: {reason}")


class InvalidReferenceCodeError(APPNError):
    """A reference code did not match the expected format."""

    def __init__(self, value: str) -> None:
        """Record the offending value.

        Args:
            value: The reference code that failed validation. Safe to log — it
                is an identifier, not a credential.
        """
        self.value = value
        super().__init__(f"Not a valid reference code: {value!r}")


class InvalidMeasurementError(APPNError):
    """A measurement failed validation: out of range, malformed, or incomplete."""

    def __init__(self, row_number: int, reason: str) -> None:
        """Record which row failed and why.

        Args:
            row_number: 1-based position of the row in its source, so the
                message points straight at the line to fix.
            reason: Human-readable description of what was wrong.
        """
        self.row_number = row_number
        self.reason = reason
        super().__init__(f"Row {row_number}: {reason}")
