/**
 * Two kinds of test the standard asks for and that matter most in research
 * code: regression tests against known-correct values, compared with a
 * tolerance, and data-validation tests at the boundary (§3.6).
 */
import { describe, expect, it } from 'vitest';

import { InvalidMeasurementError } from './errors.js';
import { ndvi, parseMeasurements } from './phenotype.js';

// Hand-calculated reference values: (NIR - red) / (NIR + red).
// Floats are compared with a tolerance, never `===` (§3.6).
const NDVI_REFERENCE_CASES = [
  { red: 0.08, nearInfrared: 0.5, expected: 0.42 / 0.58 }, // dense canopy:   0.7241...
  { red: 0.3, nearInfrared: 0.3, expected: 0 }, // equal reflectance
  { red: 0.25, nearInfrared: 0.05, expected: -0.2 / 0.3 }, // water / shadow: -0.6667...
  { red: 0, nearInfrared: 0.4, expected: 1 }, // upper bound
];

describe('ndvi', () => {
  it.each(NDVI_REFERENCE_CASES)(
    'matches the hand-calculated value for red=$red, NIR=$nearInfrared',
    ({ red, nearInfrared, expected }) => {
      expect(ndvi({ red, nearInfrared })).toBeCloseTo(expected, 12);
    },
  );

  it('is undefined when both bands are zero', () => {
    expect(() => ndvi({ red: 0, nearInfrared: 0 })).toThrow(RangeError);
  });
});

function row(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    plotCode: 'APN-000123',
    measuredAt: '2026-01-05T03:00:00+10:00',
    red: '0.08',
    nearInfrared: '0.50',
    ...overrides,
  };
}

describe('parseMeasurements', () => {
  it('converts valid rows', () => {
    // Arrange — CSV parsers hand back strings; validation converts them.
    const rows = [row(), row({ plotCode: 'APN-000124' })];

    // Act
    const measurements = parseMeasurements(rows);

    // Assert
    expect(measurements.map((m) => m.plotCode)).toEqual(['APN-000123', 'APN-000124']);
    expect(ndvi(measurements[0]!)).toBeCloseTo(0.42 / 0.58, 12);
  });

  it.each([
    { field: 'red', value: '1.2' }, // reflectance above 1
    { field: 'nearInfrared', value: '-0.1' }, // negative reflectance
    { field: 'plotCode', value: 'plot-7' }, // malformed reference code
    { field: 'measuredAt', value: '2026-01-05T03:00:00' }, // no offset (§6)
  ])('rejects an invalid $field and names row and field', ({ field, value }) => {
    // Arrange — the bad row is second, so the error must point at row 2.
    const rows = [row(), row({ [field]: value })];

    // Act / Assert
    expect(() => parseMeasurements(rows)).toThrow(new RegExp(`^Row 2: ${field}`));
  });

  it('rejects unexpected columns', () => {
    expect(() => parseMeasurements([row({ notes: 'looks fine' })])).toThrow(
      InvalidMeasurementError,
    );
  });
});
