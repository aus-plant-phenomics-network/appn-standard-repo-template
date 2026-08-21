"""Example APPN Python package.

Rename this package to something that says what it is (§3.12). The public
surface is declared explicitly in ``__all__``; anything not listed here is
internal and may change without a major version bump (§4.2).
"""

from __future__ import annotations

from appn_example.errors import (
    APPNError,
    ConfigurationError,
    IngestError,
    InvalidReferenceCodeError,
)
from appn_example.ingest import SourceRecord, fetch_records

__all__ = [
    "APPNError",
    "ConfigurationError",
    "IngestError",
    "InvalidReferenceCodeError",
    "SourceRecord",
    "fetch_records",
]

__version__ = "0.1.0"
