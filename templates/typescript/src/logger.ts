/**
 * Structured logging: one JSON object per line on stderr (§3.7).
 *
 * Create the logger once, at the entry point, and pass it down. Fields go in
 * the first argument, the message in the second:
 *
 *     logger.info({ record_count: 100 }, 'Fetched page');
 *
 * Bind per-run fields with `logger.child({ run_id })` so every line from one
 * run can be traced, even in a service handling several at once (§3.7).
 *
 * Field names match the Python template (`timestamp`, `level`, `logger`,
 * `message`, snake_case extras), so logs from both languages query the same way.
 *
 * Values under the credential-like keys in `REDACTED_PATHS` are replaced with
 * `[REDACTED]`. That is a safety net, not a licence: never log a secret.
 */
import { pino, type DestinationStream, type Level, type Logger } from 'pino';

import type { LogFormat, LogLevel } from './config.js';

export type { Logger } from 'pino';

export const REDACTED = '[REDACTED]';

const PINO_LEVELS: Readonly<Record<LogLevel, Level>> = {
  DEBUG: 'debug',
  INFO: 'info',
  WARNING: 'warn',
  ERROR: 'error',
  CRITICAL: 'fatal',
};

// Pino's labels mapped back to the names the Python logs use.
const LEVEL_NAMES: Readonly<Record<string, string>> = {
  trace: 'DEBUG',
  debug: 'DEBUG',
  info: 'INFO',
  warn: 'WARNING',
  error: 'ERROR',
  fatal: 'CRITICAL',
};

const SENSITIVE_KEYS = [
  'token',
  'apiToken',
  'api_token',
  'password',
  'secret',
  'authorization',
  'Authorization',
  'apiKey',
  'api_key',
];

/** Paths pino redacts: each sensitive key at the top level and one level down. */
export const REDACTED_PATHS = SENSITIVE_KEYS.flatMap((key) => [key, `*.${key}`]);

export interface LoggerOptions {
  /** Service name, written as the `logger` field on every line. */
  readonly name: string;
  readonly level: LogLevel;
  /** `json` for machines (the default), `text` for humans. */
  readonly format?: LogFormat;
  /** Where lines go. Defaults to stderr, leaving stdout for program output. */
  readonly destination?: DestinationStream | undefined;
}

export function createLogger(options: LoggerOptions): Logger {
  const destination = options.destination ?? pino.destination({ fd: 2, sync: true });
  const stream = options.format === 'text' ? textStream(destination) : destination;

  return pino(
    {
      level: PINO_LEVELS[options.level],
      base: { logger: options.name },
      messageKey: 'message',
      errorKey: 'exception',
      timestamp: () => `,"timestamp":"${new Date().toISOString()}"`,
      formatters: {
        level: (label) => ({ level: LEVEL_NAMES[label] ?? label.toUpperCase() }),
      },
      redact: { paths: REDACTED_PATHS, censor: REDACTED },
    },
    stream,
  );
}

/** Reformat each JSON line as `timestamp LEVEL logger message key=value ...`. */
function textStream(destination: DestinationStream): DestinationStream {
  return {
    write(line: string): void {
      const { timestamp, level, logger, message, exception, ...fields } = JSON.parse(
        line,
      ) as Record<string, unknown>;
      const head = [timestamp, level, logger, message].map(String).join(' ');
      const tail = Object.entries(fields)
        .map(
          ([key, value]) => `${key}=${typeof value === 'string' ? value : JSON.stringify(value)}`,
        )
        .join(' ');
      const stack = isErrorLike(exception) ? `\n${exception.stack}` : '';
      destination.write(`${tail === '' ? head : `${head} ${tail}`}${stack}\n`);
    },
  };
}

function isErrorLike(value: unknown): value is { stack: string } {
  return (
    typeof value === 'object' &&
    value !== null &&
    'stack' in value &&
    typeof value.stack === 'string'
  );
}
