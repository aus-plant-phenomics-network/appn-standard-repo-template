/**
 * Runtime schemas for data crossing the network boundary.
 *
 * TypeScript types vanish at runtime; API responses do not (§7). Every external
 * payload is parsed here before it reaches the rest of the codebase.
 */
import { z } from 'zod';

/** Reference codes are three uppercase letters, a hyphen, then six digits. */
const REFERENCE_CODE_PATTERN = /^[A-Z]{3}-\d{6}$/;

// Zod schemas are `<Type>Schema`; the inferred type takes the plain name (§7).
export const IngestStatusSchema = z.enum(['pending', 'inProgress', 'complete', 'failed']);
export type IngestStatus = z.infer<typeof IngestStatusSchema>;

export const DatasetSchema = z.object({
  datasetId: z.string().uuid(),
  referenceCode: z.string().regex(REFERENCE_CODE_PATTERN, 'expected format ABC-123456'),
  name: z.string().min(1),
  // Timestamps are `_at`/`At` and stored in UTC; convert for display only (§6).
  createdAt: z.string().datetime({ offset: true }),
  updatedAt: z.string().datetime({ offset: true }),
  isEmbargoed: z.boolean(),
  measurementCount: z.number().int().nonnegative(),
  status: IngestStatusSchema,
});
export type Dataset = z.infer<typeof DatasetSchema>;

/** A page of datasets, with the token needed to request the next one. */
export const DatasetPageSchema = z.object({
  records: z.array(DatasetSchema),
  nextPageToken: z.string().nullable(),
});
export type DatasetPage = z.infer<typeof DatasetPageSchema>;
