"""Plot-level phenotype measurements and the indices derived from them.

This module is the template's example of scientific code: a validated data
schema (§3.6 data validation) and a calculation with a known-correct reference
that the tests pin down with a tolerance (§3.6 scientific code). Replace it
with your own domain, keeping both habits.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Annotated

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
)

from appn_example.errors import InvalidMeasurementError, InvalidReferenceCodeError
from appn_example.ingest import ReferenceCode, parse_reference_code

# Surface reflectance is a fraction of incident light, so it lies in [0, 1].
Reflectance = Annotated[float, Field(ge=0.0, le=1.0)]


def _validate_plot_code(value: str) -> ReferenceCode:
    # Pydantic reports ValueError as a validation error; anything else escapes.
    try:
        return parse_reference_code(value)
    except InvalidReferenceCodeError as exc:
        raise ValueError(str(exc)) from exc


class Measurement(BaseModel):
    """One canopy reflectance reading for one plot.

    Attributes:
        plot_code: Reference code of the plot, e.g. ``"APN-000123"``.
        measured_at: When the reading was taken. Must carry a timezone (§6).
        red: Reflectance in the red band (around 670 nm).
        near_infrared: Reflectance in the near-infrared band (around 800 nm).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    plot_code: Annotated[str, AfterValidator(_validate_plot_code)]
    measured_at: AwareDatetime
    red: Reflectance
    near_infrared: Reflectance

    def ndvi(self) -> float:
        """Return the NDVI for this reading. See :func:`ndvi`."""
        return ndvi(red=self.red, near_infrared=self.near_infrared)


def ndvi(*, red: float, near_infrared: float) -> float:
    """Normalised Difference Vegetation Index.

    ``(NIR - red) / (NIR + red)``, which ranges from -1 to 1. Dense healthy
    canopy sits around 0.6 to 0.9; bare soil near 0.1.

    Args:
        red: Red-band reflectance.
        near_infrared: Near-infrared reflectance.

    Returns:
        The index value.

    Raises:
        ValueError: If both reflectances are zero, where NDVI is undefined.
    """
    total = near_infrared + red
    if total == 0:
        msg = "NDVI is undefined when red and near-infrared are both zero"
        raise ValueError(msg)
    return (near_infrared - red) / total


def parse_measurements(rows: Iterable[Mapping[str, object]]) -> list[Measurement]:
    """Validate raw rows (from a CSV reader, say) into measurements.

    Validation happens at the boundary, once, so the rest of the code can trust
    what it is given (§3.9: all input is untrusted).

    Args:
        rows: Raw rows keyed by field name.

    Returns:
        The validated measurements, in input order.

    Raises:
        InvalidMeasurementError: On the first invalid row, naming the row and
            the field at fault.
    """
    measurements = []
    for row_number, row in enumerate(rows, start=1):
        try:
            measurement = Measurement.model_validate(row)
        except ValidationError as exc:
            first = exc.errors()[0]
            field = ".".join(str(part) for part in first["loc"])
            raise InvalidMeasurementError(
                row_number, f"{field}: {first['msg']}"
            ) from exc
        measurements.append(measurement)
    return measurements
