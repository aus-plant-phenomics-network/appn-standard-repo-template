/**
 * End-to-end CLI run against a real HTTP server.
 *
 * Integration tests cross a real boundary (§3.6). Here that is a socket: a stub
 * catalogue listens on localhost, and the CLI talks to it with the real
 * `fetch`, real config loading and real logging. Nothing is mocked.
 */
import { mkdtempSync, writeFileSync } from 'node:fs';
import { createServer, type Server } from 'node:http';
import type { AddressInfo } from 'node:net';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

import { afterAll, beforeAll, describe, expect, it } from 'vitest';

import { EXIT_OK, EXIT_RUNTIME_ERROR, main } from '../../src/cli.js';

const API_TOKEN = 'integration-token-not-a-real-credential';

function dataset(index: number): Record<string, unknown> {
  return {
    datasetId: `3f2504e0-4f89-41d3-9a0c-0305e82c330${String(index)}`,
    referenceCode: `APN-00000${String(index)}`,
    name: `Trial ${String(index)}`,
    createdAt: '2026-01-05T00:00:00Z',
    updatedAt: '2026-01-06T00:00:00Z',
    isEmbargoed: false,
    measurementCount: index,
    status: 'complete',
  };
}

const PAGES: Record<string, unknown> = {
  first: { records: [dataset(1), dataset(2)], nextPageToken: 'page-2' },
  'page-2': { records: [dataset(3)], nextPageToken: null },
};

let server: Server;
let endpoint: string;

beforeAll(async () => {
  // Serves PAGES, and 401s any request without the expected bearer token.
  server = createServer((request, response) => {
    const url = new URL(request.url ?? '/', 'http://localhost');
    const authorised = request.headers.authorization === `Bearer ${API_TOKEN}`;
    const body = authorised
      ? PAGES[url.searchParams.get('pageToken') ?? 'first']
      : { error: 'unauthorised' };
    response.writeHead(authorised ? 200 : 401, { 'content-type': 'application/json' });
    response.end(JSON.stringify(body));
  });
  await new Promise<void>((resolve) => server.listen(0, '127.0.0.1', resolve));
  const { port } = server.address() as AddressInfo;
  endpoint = `http://127.0.0.1:${String(port)}/api/v1`;
});

afterAll(async () => {
  await new Promise((resolve) => server.close(resolve));
});

function writeConfig(): string {
  const path = join(mkdtempSync(join(tmpdir(), 'appn-integration-')), 'config.yaml');
  writeFileSync(
    path,
    `app:\n  name: "appn-example"\n  environment: "test"\nupstream:\n  endpoint: "${endpoint}"\n`,
  );
  return path;
}

function run(
  token: string,
): Promise<{ code: number; out: string[]; err: string[]; logs: string[] }> {
  const out: string[] = [];
  const err: string[] = [];
  const logs: string[] = [];
  return main(['--project', 'project-1', '--config', writeConfig()], {
    stdout: { write: (text: string) => out.push(text) },
    stderr: { write: (text: string) => err.push(text) },
    logDestination: { write: (line: string) => logs.push(line) },
    env: { APPN_EXAMPLE__UPSTREAM__API_TOKEN: token },
  }).then((code) => ({ code, out, err, logs }));
}

describe('appn-example CLI against a live HTTP server', () => {
  it('follows every page and logs JSON with one run_id and no token', async () => {
    // Act
    const { code, out, logs } = await run(API_TOKEN);

    // Assert — the data
    expect(code).toBe(EXIT_OK);
    expect(
      out.map((line) => (JSON.parse(line) as { referenceCode: string }).referenceCode),
    ).toEqual(['APN-000001', 'APN-000002', 'APN-000003']);

    // Assert — the logs
    const entries = logs.map((line) => JSON.parse(line) as Record<string, unknown>);
    expect(entries.map((entry) => entry['message'])).toEqual([
      'Listing datasets started',
      'Fetched page',
      'Fetched page',
      'Listing datasets finished',
    ]);
    expect(new Set(entries.map((entry) => entry['run_id'])).size).toBe(1);
    expect(logs.join('')).not.toContain(API_TOKEN);
  });

  it('fails cleanly when the server rejects the token', async () => {
    // Act
    const { code, err } = await run('wrong-token');

    // Assert
    expect(code).toBe(EXIT_RUNTIME_ERROR);
    expect(err.join('')).toContain('HTTP 401');
  });
});
