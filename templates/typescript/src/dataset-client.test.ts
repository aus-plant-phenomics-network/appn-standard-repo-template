/**
 * Tests sit beside the file they cover (§7). Names describe the scenario and
 * the expected outcome (§3.6).
 */
import { describe, expect, it, vi } from 'vitest';

import { fetchDatasetById, fetchDatasetsByProject } from './dataset-client.js';
import { IngestError } from './errors.js';

const ENDPOINT = 'https://catalogue.invalid/api/v1';

const sampleDataset = {
  datasetId: '3f2504e0-4f89-41d3-9a0c-0305e82c3301',
  referenceCode: 'APN-000123',
  name: 'Glasshouse trial 4',
  createdAt: '2026-01-05T00:00:00Z',
  updatedAt: '2026-01-06T00:00:00Z',
  isEmbargoed: false,
  measurementCount: 42,
  status: 'complete',
};

function stubFetch(...responses: Response[]): typeof fetch {
  const impl = vi.fn();
  for (const response of responses) {
    impl.mockResolvedValueOnce(response);
  }
  return impl;
}

function jsonResponse(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'content-type': 'application/json' },
  });
}

describe('fetchDatasetById', () => {
  it('returns a parsed dataset for a well-formed response', async () => {
    // Arrange
    const fetchImpl = stubFetch(jsonResponse(sampleDataset));

    // Act
    const dataset = await fetchDatasetById(sampleDataset.datasetId, {
      endpoint: ENDPOINT,
      fetchImpl,
    });

    // Assert
    expect(dataset.referenceCode).toBe('APN-000123');
    expect(dataset.measurementCount).toBe(42);
  });

  it('throws IngestError when the payload does not match the schema', async () => {
    // Arrange — a 200 with the wrong shape is still a failure.
    const fetchImpl = stubFetch(jsonResponse({ datasetId: 'not-a-uuid' }));

    // Act / Assert
    await expect(
      fetchDatasetById('3f2504e0-4f89-41d3-9a0c-0305e82c3301', { endpoint: ENDPOINT, fetchImpl }),
    ).rejects.toThrow(IngestError);
  });

  it('throws IngestError carrying the status code on a 503', async () => {
    // Arrange
    const fetchImpl = stubFetch(jsonResponse({ message: 'unavailable' }, 503));

    // Act / Assert
    await expect(
      fetchDatasetById('3f2504e0-4f89-41d3-9a0c-0305e82c3301', { endpoint: ENDPOINT, fetchImpl }),
    ).rejects.toThrow(/HTTP 503/);
  });
});

describe('fetchDatasetsByProject', () => {
  it('follows the page token until the source reports no more pages', async () => {
    // Arrange
    const second = { ...sampleDataset, datasetId: '9f2504e0-4f89-41d3-9a0c-0305e82c3302' };
    const fetchImpl = stubFetch(
      jsonResponse({ records: [sampleDataset], nextPageToken: 'page-2' }),
      jsonResponse({ records: [second], nextPageToken: null }),
    );

    // Act
    const collected = [];
    for await (const dataset of fetchDatasetsByProject('project-1', {
      endpoint: ENDPOINT,
      fetchImpl,
    })) {
      collected.push(dataset.datasetId);
    }

    // Assert
    expect(collected).toEqual([sampleDataset.datasetId, second.datasetId]);
  });
});
