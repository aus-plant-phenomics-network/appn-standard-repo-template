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
    InvalidMeasurementError,
    InvalidReferenceCodeError,
)
from appn_example.ingest import SourceRecord, fetch_records
from appn_example.phenotype import Measurement, ndvi, parse_measurements

__all__ = [
    "APPNError",
    "ConfigurationError",
    "IngestError",
    "InvalidMeasurementError",
    "InvalidReferenceCodeError",
    "Measurement",
    "SourceRecord",
    "fetch_records",
    "ndvi",
    "parse_measurements",
]

__version__ = "0.1.0"
