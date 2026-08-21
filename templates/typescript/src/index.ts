// Public surface of the package. Named exports only (§7).
export { DatasetSchema, IngestStatusSchema } from './dataset-schema.js';
export type { Dataset, IngestStatus } from './dataset-schema.js';
export { fetchDatasetById, fetchDatasetsByProject } from './dataset-client.js';
export { IngestError, InvalidReferenceCodeError } from './errors.js';
