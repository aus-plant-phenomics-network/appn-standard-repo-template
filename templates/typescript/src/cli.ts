#!/usr/bin/env node
/**
 * Command-line entry point: list a project's datasets as JSON lines on stdout.
 *
 * Keep this layer thin: parse arguments, load configuration, create the logger,
 * call into the library, translate errors into exit codes. `main` takes its I/O
 * as a parameter so tests can run it in-process.
 */
import { randomUUID } from 'node:crypto';
import { realpathSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';

import type { DestinationStream } from 'pino';

import { loadConfig } from './config.js';
import { fetchDatasetsByProject } from './dataset-client.js';
import { AppnError, ConfigurationError } from './errors.js';
import { createLogger } from './logger.js';

export const EXIT_OK = 0;
export const EXIT_RUNTIME_ERROR = 1;
export const EXIT_USAGE_ERROR = 2;
export const EXIT_CONFIGURATION_ERROR = 2;

const USAGE = `Usage: appn-example --project <id> [--config <path>]

List every dataset in a project as JSON lines on stdout. Logs go to stderr.

Options:
  -p, --project <id>    Project to list.
  -c, --config <path>   YAML config file. Defaults to $APPN_EXAMPLE_CONFIG,
                        then config/config.yaml.
  -h, --help            Show this message.
`;

interface Writer {
  write(text: string): unknown;
}

export interface CliIo {
  readonly stdout: Writer;
  readonly stderr: Writer;
  readonly env: Readonly<Record<string, string | undefined>>;
  /** Where log lines go. Defaults to stderr. */
  readonly logDestination?: DestinationStream | undefined;
}

const processIo: CliIo = { stdout: process.stdout, stderr: process.stderr, env: process.env };

export async function main(argv: readonly string[], io: CliIo = processIo): Promise<number> {
  let values: {
    project?: string | undefined;
    config?: string | undefined;
    help?: boolean | undefined;
  };
  try {
    ({ values } = parseArgs({
      args: [...argv],
      options: {
        project: { type: 'string', short: 'p' },
        config: { type: 'string', short: 'c' },
        help: { type: 'boolean', short: 'h' },
      },
      strict: true,
      allowPositionals: false,
    }));
  } catch (error) {
    io.stderr.write(`${error instanceof Error ? error.message : String(error)}\n\n${USAGE}`);
    return EXIT_USAGE_ERROR;
  }

  if (values.help === true) {
    io.stdout.write(USAGE);
    return EXIT_OK;
  }
  if (values.project === undefined || values.project === '') {
    io.stderr.write(`--project is required\n\n${USAGE}`);
    return EXIT_USAGE_ERROR;
  }

  let config;
  try {
    config = loadConfig({ path: values.config, env: io.env });
  } catch (error) {
    // Configuration problems are the user's to fix; a stack trace is noise.
    if (error instanceof ConfigurationError) {
      io.stderr.write(`Configuration error: ${error.message}\n`);
      return EXIT_CONFIGURATION_ERROR;
    }
    throw error;
  }

  // Every line logged during this run carries the same run_id (§3.7).
  const logger = createLogger({
    name: config.app.name,
    level: config.app.logLevel,
    format: config.app.logFormat,
    destination: io.logDestination,
  }).child({ environment: config.app.environment, run_id: randomUUID() });

  const projectId = values.project;
  logger.info({ project_id: projectId }, 'Listing datasets started');
  try {
    let datasetCount = 0;
    const datasets = fetchDatasetsByProject(
      projectId,
      {
        endpoint: config.upstream.endpoint,
        timeoutMs: config.upstream.timeoutMs,
        apiToken: config.upstream.apiToken,
        logger,
      },
      config.upstream.pageSize,
    );
    for await (const dataset of datasets) {
      io.stdout.write(`${JSON.stringify(dataset)}\n`);
      datasetCount += 1;
    }
    logger.info({ dataset_count: datasetCount }, 'Listing datasets finished');
    return EXIT_OK;
  } catch (error) {
    if (error instanceof AppnError) {
      logger.error(error, 'Listing datasets failed');
      io.stderr.write(`${error.message}\n`);
      return EXIT_RUNTIME_ERROR;
    }
    throw error;
  }
}

/** True when this file is the program being run, including through an npm bin symlink. */
function isEntryPoint(): boolean {
  const entry = process.argv[1];
  return entry !== undefined && import.meta.url === pathToFileURL(realpathSync(entry)).href;
}

if (isEntryPoint()) {
  process.exitCode = await main(process.argv.slice(2));
}
