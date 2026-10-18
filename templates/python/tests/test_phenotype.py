"""Tests for :mod:`appn_example.phenotype`.

Two kinds of test the standard asks for and that matter most in research code:
regression tests against known-correct values, compared with a tolerance, and
data-validation tests at the boundary (§3.6).
"""

from __future__ import annotations

import pytest

from appn_example.errors import InvalidMeasurementError
from appn_example.phenotype import ndvi, parse_measurements

# Hand-calculated reference values: (NIR - red) / (NIR + red).
# Floats are compared with a tolerance, never `==` (§3.6).
NDVI_REFERENCE_CASES = [
    # red, near_infrared, expected
    (0.08, 0.50, 0.42 / 0.58),  # dense canopy:   0.7241...
    (0.30, 0.30, 0.0),  # equal reflectance
    (0.25, 0.05, -0.20 / 0.30),  # water / shadow: -0.6667...
    (0.0, 0.40, 1.0),  # upper bound
]


@pytest.mark.parametrize(("red", "near_infrared", "expected"), NDVI_REFERENCE_CASES)
def test_ndvi_matches_hand_calculated_reference(
    red: float, near_infrared: float, expected: float
) -> None:
    assert ndvi(red=red, near_infrared=near_infrared) == pytest.approx(
        expected, abs=1e-12
    )


def test_ndvi_is_undefined_when_both_bands_are_zero() -> None:
    with pytest.raises(ValueError, match="undefined"):
        ndvi(red=0.0, near_infrared=0.0)


def _row(**overrides: object) -> dict[str, object]:
    row: dict[str, object] = {
        "plot_code": "APN-000123",
        "measured_at": "2026-01-05T03:00:00+10:00",
        "red": "0.08",
        "near_infrared": "0.50",
    }
    row.update(overrides)
    return row


def test_parse_measurements_converts_valid_rows() -> None:
    # Arrange — CSV readers hand back strings; validation converts them.
    rows = [_row(), _row(plot_code="APN-000124")]

    # Act
    measurements = parse_measurements(rows)

    # Assert
    assert [m.plot_code for m in measurements] == ["APN-000123", "APN-000124"]
    assert measurements[0].ndvi() == pytest.approx(0.42 / 0.58)


@pytest.mark.parametrize(
    ("bad_field", "bad_value", "expected_message"),
    [
        ("red", "1.2", "red"),  # reflectance above 1
        ("near_infrared", "-0.1", "near_infrared"),  # negative reflectance
        ("plot_code", "plot-7", "plot_code"),  # malformed reference code
        ("measured_at", "2026-01-05T03:00:00", "measured_at"),  # no timezone (§6)
    ],
)
def test_parse_measurements_rejects_invalid_values(
    bad_field: str, bad_value: str, expected_message: str
) -> None:
    # Arrange — the bad row is second, so the error must point at row 2.
    rows = [_row(), _row(**{bad_field: bad_value})]

    # Act / Assert
    with pytest.raises(InvalidMeasurementError, match=f"Row 2: {expected_message}"):
        parse_measurements(rows)


def test_parse_measurements_rejects_unexpected_columns() -> None:
    with pytest.raises(InvalidMeasurementError, match="Row 1: notes"):
        parse_measurements([_row(notes="looks fine")])
