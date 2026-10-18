/**
 * Client for the dataset catalogue API.
 *
 * File names are kebab-case and match the primary export's subject
 * (`dataset-client.ts` exports `fetchDatasetById`). Async functions that fetch
 * are named for the resource, not for the verb "get" (§7).
 */
import { DatasetPageSchema, DatasetSchema, type Dataset } from './dataset-schema.js';
import { IngestError } from './errors.js';
import type { Logger } from './logger.js';

const DEFAULT_TIMEOUT_MS = 30_000;
const DEFAULT_PAGE_SIZE = 100;

export interface FetchOptions {
  /** Base URL of the catalogue API, without a trailing slash. */
  readonly endpoint: string;
  /** Abandon the request after this many milliseconds. */
  readonly timeoutMs?: number | undefined;
  /** Sent as a bearer token, if the API needs one. Never logged. */
  readonly apiToken?: string | undefined;
  /** Receives one line per page fetched. */
  readonly logger?: Logger | undefined;
  /** Injected in tests; defaults to the global `fetch`. */
  readonly fetchImpl?: typeof fetch | undefined;
}

/** Retrieve a single dataset by its identifier. */
export async function fetchDatasetById(datasetId: string, options: FetchOptions): Promise<Dataset> {
  const body = await requestJson(`${options.endpoint}/datasets/${datasetId}`, options);

  // Validate at the boundary — never trust the shape of a response (§7).
  const parsed = DatasetSchema.safeParse(body);
  if (!parsed.success) {
    throw new IngestError(options.endpoint, `unexpected dataset payload: ${parsed.error.message}`);
  }
  return parsed.data;
}

/**
 * Retrieve every dataset belonging to a project, following pagination.
 *
 * Yields page by page so a large project does not have to fit in memory at
 * once.
 */
export async function* fetchDatasetsByProject(
  projectId: string,
  options: FetchOptions,
  pageSize: number = DEFAULT_PAGE_SIZE,
): AsyncGenerator<Dataset, void, undefined> {
  let pageToken: string | null = null;
  let pageNumber = 0;

  do {
    const url = new URL(`${options.endpoint}/projects/${projectId}/datasets`);
    url.searchParams.set('pageSize', String(pageSize));
    if (pageToken !== null) {
      url.searchParams.set('pageToken', pageToken);
    }

    const body = await requestJson(url.toString(), options);
    const parsed = DatasetPageSchema.safeParse(body);
    if (!parsed.success) {
      throw new IngestError(options.endpoint, `unexpected page payload: ${parsed.error.message}`);
    }

    pageNumber += 1;
    options.logger?.info(
      { page_number: pageNumber, record_count: parsed.data.records.length },
      'Fetched page',
    );

    yield* parsed.data.records;
    pageToken = parsed.data.nextPageToken;
  } while (pageToken !== null);
}

/** Issue a GET and return the decoded JSON body, or throw `IngestError`. */
async function requestJson(url: string, options: FetchOptions): Promise<unknown> {
  const fetchImpl = options.fetchImpl ?? globalThis.fetch;
  const timeoutMs = options.timeoutMs ?? DEFAULT_TIMEOUT_MS;

  let response: Response;
  try {
    response = await fetchImpl(url, {
      headers: {
        accept: 'application/json',
        ...(options.apiToken === undefined ? {} : { authorization: `Bearer ${options.apiToken}` }),
      },
      signal: AbortSignal.timeout(timeoutMs),
    });
  } catch (cause) {
    // Catch, add context, rethrow. Never swallow (§3.7).
    throw new IngestError(options.endpoint, 'transport failure', { cause });
  }

  if (!response.ok) {
    throw new IngestError(options.endpoint, `HTTP ${String(response.status)}`);
  }

  try {
    return await response.json();
  } catch (cause) {
    throw new IngestError(options.endpoint, 'response body was not valid JSON', { cause });
  }
}
