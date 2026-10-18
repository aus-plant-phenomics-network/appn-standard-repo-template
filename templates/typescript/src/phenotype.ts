/**
 * Plot-level phenotype measurements and the indices derived from them.
 *
 * This module is the template's example of scientific code: a validated data
 * schema (§3.6 data validation) and a calculation with a known-correct
 * reference that the tests pin down with a tolerance (§3.6 scientific code).
 * Replace it with your own domain, keeping both habits.
 */
import { z } from 'zod';

import { InvalidMeasurementError } from './errors.js';

/** Surface reflectance is a fraction of incident light, so it lies in [0, 1]. */
const ReflectanceSchema = z.coerce.number().min(0).max(1);

export const MeasurementSchema = z
  .object({
    plotCode: z.string().regex(/^[A-Z]{3}-\d{6}$/, 'expected format ABC-123456'),
    // Timestamps must carry an offset; stored in UTC, converted for display (§6).
    measuredAt: z.string().datetime({ offset: true }),
    red: ReflectanceSchema,
    nearInfrared: ReflectanceSchema,
  })
  .strict();
export type Measurement = z.infer<typeof MeasurementSchema>;

/**
 * Normalised Difference Vegetation Index: `(NIR - red) / (NIR + red)`.
 *
 * Ranges from -1 to 1. Dense healthy canopy sits around 0.6 to 0.9; bare soil
 * near 0.1. Throws `RangeError` when both bands are zero, where it is undefined.
 */
export function ndvi(reflectance: { readonly red: number; readonly nearInfrared: number }): number {
  const { red, nearInfrared } = reflectance;
  const total = nearInfrared + red;
  if (total === 0) {
    throw new RangeError('NDVI is undefined when red and near-infrared are both zero');
  }
  return (nearInfrared - red) / total;
}

/**
 * Validate raw rows (from a CSV parser, say) into measurements.
 *
 * Validation happens once, at the boundary, so the rest of the code can trust
 * what it is given (§3.9: all input is untrusted). Throws
 * `InvalidMeasurementError` on the first bad row, naming the row and field.
 */
export function parseMeasurements(rows: Iterable<unknown>): Measurement[] {
  const measurements: Measurement[] = [];
  let rowNumber = 0;
  for (const row of rows) {
    rowNumber += 1;
    const parsed = MeasurementSchema.safeParse(row);
    if (!parsed.success) {
      const [issue] = parsed.error.issues;
      const field = issue?.path.join('.') ?? '';
      const reason =
        field === '' ? (issue?.message ?? 'invalid') : `${field}: ${issue?.message ?? 'invalid'}`;
      throw new InvalidMeasurementError(rowNumber, reason);
    }
    measurements.push(parsed.data);
  }
  return measurements;
}
