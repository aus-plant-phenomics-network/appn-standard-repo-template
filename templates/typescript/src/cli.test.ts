/**
 * Tests for the CLI layer only: arguments, exit codes, messages. `fetch` is
 * stubbed; the real HTTP path is covered by tests/integration.
 */
import { mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

import { afterEach, describe, expect, it, vi } from 'vitest';

import {
  EXIT_CONFIGURATION_ERROR,
  EXIT_OK,
  EXIT_RUNTIME_ERROR,
  EXIT_USAGE_ERROR,
  main,
  type CliIo,
} from './cli.js';

const CONFIG_YAML = `
app:
  name: "appn-example"
  environment: "test"
upstream:
  endpoint: "https://catalogue.invalid/api/v1"
`;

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

function writeConfig(): string {
  const path = join(mkdtempSync(join(tmpdir(), 'appn-cli-')), 'config.yaml');
  writeFileSync(path, CONFIG_YAML);
  return path;
}

function fakeIo(
  env: Record<string, string> = {},
): CliIo & { out: string[]; err: string[]; logs: string[] } {
  const out: string[] = [];
  const err: string[] = [];
  const logs: string[] = [];
  return {
    out,
    err,
    logs,
    stdout: { write: (text: string) => out.push(text) },
    stderr: { write: (text: string) => err.push(text) },
    logDestination: { write: (line: string) => logs.push(line) },
    env: { APPN_EXAMPLE__UPSTREAM__API_TOKEN: 'test-token-not-a-real-credential', ...env },
  };
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe('main', () => {
  it('prints each dataset as a JSON line and exits 0', async () => {
    // Arrange
    vi.stubGlobal(
      'fetch',
      vi
        .fn()
        .mockResolvedValue(
          new Response(JSON.stringify({ records: [sampleDataset], nextPageToken: null })),
        ),
    );
    const io = fakeIo();

    // Act
    const code = await main(['--project', 'project-1', '--config', writeConfig()], io);

    // Assert
    expect(code).toBe(EXIT_OK);
    expect(
      io.out.map((line) => (JSON.parse(line) as { referenceCode: string }).referenceCode),
    ).toEqual(['APN-000123']);
  });

  it('exits 1 with the upstream error on stderr', async () => {
    // Arrange
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('unavailable', { status: 503 })));
    const io = fakeIo();

    // Act
    const code = await main(['--project', 'project-1', '--config', writeConfig()], io);

    // Assert
    expect(code).toBe(EXIT_RUNTIME_ERROR);
    expect(io.err.join('')).toContain('HTTP 503');
  });

  it('exits 2 and says what to fix on a configuration error', async () => {
    // Arrange — no token.
    const io = fakeIo({ APPN_EXAMPLE__UPSTREAM__API_TOKEN: '' });

    // Act
    const code = await main(['--project', 'project-1', '--config', writeConfig()], io);

    // Assert
    expect(code).toBe(EXIT_CONFIGURATION_ERROR);
    expect(io.err.join('')).toMatch(/^Configuration error: .*api_token/);
  });

  it('exits 2 with usage when --project is missing', async () => {
    const io = fakeIo();
    expect(await main([], io)).toBe(EXIT_USAGE_ERROR);
    expect(io.err.join('')).toContain('Usage:');
  });

  it('exits 2 with usage on an unknown option', async () => {
    const io = fakeIo();
    expect(await main(['--project', 'p', '--verbose'], io)).toBe(EXIT_USAGE_ERROR);
    expect(io.err.join('')).toContain('--verbose');
  });

  it('prints usage to stdout for --help', async () => {
    const io = fakeIo();
    expect(await main(['--help'], io)).toBe(EXIT_OK);
    expect(io.out.join('')).toContain('Usage:');
  });
});
