import { mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

import { describe, expect, it } from 'vitest';

import { loadConfig } from './config.js';
import { ConfigurationError } from './errors.js';

const VALID_CONFIG_YAML = `
app:
  name: "appn-example"
  environment: "test"
  log_level: "INFO"
  log_format: "json"
upstream:
  endpoint: "https://catalogue.invalid/api/v1"
  timeout_seconds: 30
  page_size: 100
`;

const TOKEN = 'test-token-not-a-real-credential';
const SECRET_ENV = { APPN_EXAMPLE__UPSTREAM__API_TOKEN: TOKEN };

function writeConfig(contents: string = VALID_CONFIG_YAML): string {
  const path = join(mkdtempSync(join(tmpdir(), 'appn-config-')), 'config.yaml');
  writeFileSync(path, contents);
  return path;
}

describe('loadConfig', () => {
  it('reads the file and takes the secret from the environment', () => {
    // Act
    const config = loadConfig({ path: writeConfig(), env: SECRET_ENV });

    // Assert
    expect(config.upstream.endpoint).toBe('https://catalogue.invalid/api/v1');
    expect(config.upstream.timeoutMs).toBe(30_000);
    expect(config.upstream.apiToken).toBe(TOKEN);
    expect(config.app.logFormat).toBe('json');
  });

  it('reads the path from APPN_EXAMPLE_CONFIG', () => {
    // Act
    const config = loadConfig({ env: { ...SECRET_ENV, APPN_EXAMPLE_CONFIG: writeConfig() } });

    // Assert
    expect(config.app.environment).toBe('test');
  });

  it('lets the environment override file values', () => {
    // Arrange — environment values are strings; validation converts them.
    const env = {
      ...SECRET_ENV,
      APPN_EXAMPLE__UPSTREAM__TIMEOUT_SECONDS: '60',
      APPN_EXAMPLE__APP__LOG_LEVEL: 'debug',
    };

    // Act
    const config = loadConfig({ path: writeConfig(), env });

    // Assert
    expect(config.upstream.timeoutMs).toBe(60_000);
    expect(config.app.logLevel).toBe('DEBUG');
  });

  it('names the variable to set when the token is missing', () => {
    expect(() => loadConfig({ path: writeConfig(), env: {} })).toThrow(
      /upstream\.api_token.*APPN_EXAMPLE__UPSTREAM__API_TOKEN/,
    );
  });

  it('rejects a token in the config file (§3.9)', () => {
    // Arrange
    const path = writeConfig(`${VALID_CONFIG_YAML}  api_token: "oops"\n`);

    // Act / Assert
    expect(() => loadConfig({ path, env: SECRET_ENV })).toThrow(/must not be set in/);
  });

  it('rejects an unknown key rather than ignoring it', () => {
    // Arrange — a typo must fail loudly.
    const env = { ...SECRET_ENV, APPN_EXAMPLE__UPSTREAM__TIMOUT_SECONDS: '60' };

    // Act / Assert
    expect(() => loadConfig({ path: writeConfig(), env })).toThrow(/timout_seconds/);
  });

  it.each(['http://catalogue.invalid/api/v1', 'ftp://catalogue.invalid', 'not a url'])(
    'rejects the non-TLS endpoint %s',
    (endpoint) => {
      const env = { ...SECRET_ENV, APPN_EXAMPLE__UPSTREAM__ENDPOINT: endpoint };
      expect(() => loadConfig({ path: writeConfig(), env })).toThrow(/must use https/);
    },
  );

  it('allows plain http for localhost', () => {
    // Arrange
    const env = { ...SECRET_ENV, APPN_EXAMPLE__UPSTREAM__ENDPOINT: 'http://127.0.0.1:8080' };

    // Act
    const config = loadConfig({ path: writeConfig(), env });

    // Assert
    expect(config.upstream.endpoint).toBe('http://127.0.0.1:8080');
  });

  it('rejects a non-numeric timeout', () => {
    const env = { ...SECRET_ENV, APPN_EXAMPLE__UPSTREAM__TIMEOUT_SECONDS: 'thirty' };
    expect(() => loadConfig({ path: writeConfig(), env })).toThrow(/upstream\.timeout_seconds/);
  });

  it('reports a missing file', () => {
    expect(() => loadConfig({ path: join(tmpdir(), 'absent', 'config.yaml'), env: {} })).toThrow(
      ConfigurationError,
    );
  });

  it('reports malformed YAML', () => {
    expect(() => loadConfig({ path: writeConfig('app: [unclosed'), env: {} })).toThrow(
      /not valid YAML/,
    );
  });
});
