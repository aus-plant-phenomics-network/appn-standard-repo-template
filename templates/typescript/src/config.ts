/**
 * Application configuration, validated at startup.
 *
 * Settings come from a YAML file (`config/config.yaml` by default), with any
 * value overridable from the environment (§3.9, §9.1):
 *
 *     APPN_EXAMPLE__UPSTREAM__TIMEOUT_SECONDS=60   ->  upstream.timeout_seconds
 *
 * Secrets never live in the file. `upstream.api_token` is read from the
 * environment only (`APPN_EXAMPLE__UPSTREAM__API_TOKEN`), and a file that tries
 * to set it is rejected.
 *
 * Invalid configuration throws `ConfigurationError` before any work begins,
 * naming every offending key (§3.7).
 */
import { readFileSync } from 'node:fs';

import { parse as parseYaml } from 'yaml';
import { z } from 'zod';

import { ConfigurationError } from './errors.js';

export const CONFIG_PATH_VARIABLE = 'APPN_EXAMPLE_CONFIG';
export const DEFAULT_CONFIG_PATH = 'config/config.yaml';
export const ENV_OVERRIDE_PREFIX = 'APPN_EXAMPLE__';
const ENV_NESTING_DELIMITER = '__';

/** Keys that must come from the environment, never from a file in the repo. */
const SECRET_KEYS: readonly (readonly [string, string])[] = [['upstream', 'api_token']];

// URL.hostname keeps the brackets on IPv6 literals.
const LOOPBACK_HOSTS = new Set(['localhost', '127.0.0.1', '[::1]']);

export const LOG_LEVELS = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'] as const;
export type LogLevel = (typeof LOG_LEVELS)[number];
export type LogFormat = 'json' | 'text';

/** §3.9: TLS on external endpoints. Plain HTTP only for loopback (local dev, tests). */
function isAllowedEndpoint(value: string): boolean {
  if (!URL.canParse(value)) {
    return false;
  }
  const url = new URL(value);
  return (
    url.protocol === 'https:' || (url.protocol === 'http:' && LOOPBACK_HOSTS.has(url.hostname))
  );
}

// The file's shape, in the file's snake_case. `.strict()` turns a typo such as
// `timout_seconds` into a startup error instead of a silently ignored key.
// Environment values arrive as strings, so numbers are coerced.
const ConfigFileSchema = z
  .object({
    app: z
      .object({
        name: z.string().min(1),
        environment: z.enum(['development', 'test', 'production']),
        log_level: z.preprocess(
          (value) => (typeof value === 'string' ? value.toUpperCase() : value),
          z.enum(LOG_LEVELS).default('INFO'),
        ),
        log_format: z.enum(['json', 'text']).default('json'),
      })
      .strict(),
    upstream: z
      .object({
        endpoint: z
          .string()
          .refine(isAllowedEndpoint, 'must use https (plain http is only allowed for localhost)'),
        api_token: z.string().min(1),
        timeout_seconds: z.coerce.number().positive().default(30),
        page_size: z.coerce.number().int().positive().default(100),
      })
      .strict(),
  })
  .strict();

/** Resolved, validated settings. */
export interface Config {
  readonly app: {
    readonly name: string;
    readonly environment: 'development' | 'test' | 'production';
    readonly logLevel: LogLevel;
    readonly logFormat: LogFormat;
  };
  readonly upstream: {
    readonly endpoint: string;
    /** Bearer token. From the environment only; never log it. */
    readonly apiToken: string;
    readonly timeoutMs: number;
    readonly pageSize: number;
  };
}

export interface LoadConfigOptions {
  /** Config file. Defaults to `$APPN_EXAMPLE_CONFIG`, then `config/config.yaml`. */
  readonly path?: string | undefined;
  /** Environment to read. Defaults to `process.env`; tests pass their own. */
  readonly env?: Readonly<Record<string, string | undefined>> | undefined;
}

/** Load the YAML file, apply environment overrides, and validate the result. */
export function loadConfig(options: LoadConfigOptions = {}): Config {
  const env = options.env ?? process.env;
  const path = options.path ?? env[CONFIG_PATH_VARIABLE] ?? DEFAULT_CONFIG_PATH;

  const raw = readYaml(path);
  rejectSecretsInFile(raw, path);
  const merged = applyEnvOverrides(raw, env);

  const parsed = ConfigFileSchema.safeParse(merged);
  if (!parsed.success) {
    throw new ConfigurationError(describe(parsed.error, path));
  }

  const { app, upstream } = parsed.data;
  return {
    app: {
      name: app.name,
      environment: app.environment,
      logLevel: app.log_level,
      logFormat: app.log_format,
    },
    upstream: {
      endpoint: upstream.endpoint,
      apiToken: upstream.api_token,
      timeoutMs: upstream.timeout_seconds * 1000,
      pageSize: upstream.page_size,
    },
  };
}

type RawConfig = Record<string, unknown>;

function isRecord(value: unknown): value is RawConfig {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function readYaml(path: string): RawConfig {
  let text: string;
  try {
    text = readFileSync(path, 'utf8');
  } catch (cause) {
    throw new ConfigurationError(
      `config file not found: ${path} (set ${CONFIG_PATH_VARIABLE} or pass --config)`,
      { cause },
    );
  }

  let loaded: unknown;
  try {
    loaded = parseYaml(text);
  } catch (cause) {
    throw new ConfigurationError(`${path} is not valid YAML`, { cause });
  }

  if (loaded === null || loaded === undefined) {
    return {};
  }
  if (!isRecord(loaded)) {
    throw new ConfigurationError(`${path} must contain a mapping at the top level`);
  }
  return loaded;
}

function rejectSecretsInFile(raw: RawConfig, path: string): void {
  for (const [section, key] of SECRET_KEYS) {
    const values = raw[section];
    if (isRecord(values) && key in values) {
      throw new ConfigurationError(
        `${section}.${key} must not be set in ${path}; set ${envVariableFor(section, key)} instead`,
      );
    }
  }
}

/** Overlay `APPN_EXAMPLE__SECTION__KEY` variables onto the file contents. */
function applyEnvOverrides(
  raw: RawConfig,
  env: Readonly<Record<string, string | undefined>>,
): RawConfig {
  const merged: RawConfig = Object.fromEntries(
    Object.entries(raw).map(([key, value]) => [key, isRecord(value) ? { ...value } : value]),
  );

  for (const [variable, value] of Object.entries(env)) {
    if (!variable.startsWith(ENV_OVERRIDE_PREFIX) || value === undefined) {
      continue;
    }
    const path = variable
      .slice(ENV_OVERRIDE_PREFIX.length)
      .toLowerCase()
      .split(ENV_NESTING_DELIMITER);
    setNested(merged, path, value);
  }
  return merged;
}

function setNested(target: RawConfig, path: readonly string[], value: string): void {
  const sections = path.slice(0, -1);
  const leaf = path.at(-1);
  if (leaf === undefined) {
    return;
  }
  let node = target;
  for (const section of sections) {
    const child = node[section];
    if (isRecord(child)) {
      node = child;
    } else {
      const created: RawConfig = {};
      node[section] = created;
      node = created;
    }
  }
  node[leaf] = value;
}

function envVariableFor(...path: readonly string[]): string {
  return ENV_OVERRIDE_PREFIX + path.map((part) => part.toUpperCase()).join(ENV_NESTING_DELIMITER);
}

/** Summarise validation issues by key, with a hint for secrets. */
function describe(error: z.ZodError, path: string): string {
  const problems = error.issues.map((issue) => {
    const location = issue.path.map(String);
    let problem = `${location.join('.')}: ${issue.message}`;
    const isSecret = SECRET_KEYS.some(
      ([section, key]) => location[0] === section && location[1] === key,
    );
    if (isSecret) {
      problem += ` (set ${envVariableFor(...location)})`;
    }
    return problem;
  });
  return `invalid configuration in ${path} or environment: ${problems.join('; ')}`;
}
