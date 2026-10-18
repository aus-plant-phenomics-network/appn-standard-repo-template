import { describe, expect, it } from 'vitest';

import { createLogger, REDACTED } from './logger.js';

/** Collects what the logger writes, one entry per line. */
function captureLines(): { lines: string[]; write: (line: string) => void } {
  const lines: string[] = [];
  return { lines, write: (line) => lines.push(...line.trimEnd().split('\n')) };
}

function parse(line: string | undefined): Record<string, unknown> {
  return JSON.parse(line ?? '{}') as Record<string, unknown>;
}

describe('createLogger', () => {
  it('writes JSON by default, with the same field names as the Python template', () => {
    // Arrange
    const sink = captureLines();
    const logger = createLogger({ name: 'appn-example', level: 'INFO', destination: sink });

    // Act
    logger.info({ record_count: 100 }, 'Fetched page');

    // Assert
    const entry = parse(sink.lines[0]);
    expect(entry).toMatchObject({
      level: 'INFO',
      logger: 'appn-example',
      message: 'Fetched page',
      record_count: 100,
    });
    expect(String(entry['timestamp'])).toMatch(/Z$/);
  });

  it('adds child fields to every line', () => {
    // Arrange
    const sink = captureLines();
    const logger = createLogger({ name: 'appn-example', level: 'INFO', destination: sink });

    // Act
    logger.child({ run_id: 'run-1' }).info('inside');

    // Assert
    expect(parse(sink.lines[0])['run_id']).toBe('run-1');
  });

  it.each(['token', 'apiToken', 'password', 'authorization'])('redacts the %s field', (key) => {
    // Arrange
    const sink = captureLines();
    const logger = createLogger({ name: 'appn-example', level: 'INFO', destination: sink });

    // Act
    logger.info({ [key]: 'real-secret-value' }, 'request sent');

    // Assert — §3.7: never log credentials, even by accident.
    expect(sink.lines.join('\n')).not.toContain('real-secret-value');
    expect(parse(sink.lines[0])[key]).toBe(REDACTED);
  });

  it('redacts nested credentials', () => {
    // Arrange
    const sink = captureLines();
    const logger = createLogger({ name: 'appn-example', level: 'INFO', destination: sink });

    // Act
    logger.info({ headers: { authorization: 'Bearer abc' } }, 'request sent');

    // Assert
    expect(sink.lines.join('\n')).not.toContain('Bearer abc');
  });

  it('maps level names to the Python ones', () => {
    // Arrange
    const sink = captureLines();
    const logger = createLogger({ name: 'appn-example', level: 'DEBUG', destination: sink });

    // Act
    logger.warn('slow');
    logger.fatal('down');

    // Assert
    expect(sink.lines.map((line) => parse(line)['level'])).toEqual(['WARNING', 'CRITICAL']);
  });

  it('filters lines below the configured level', () => {
    // Arrange
    const sink = captureLines();
    const logger = createLogger({ name: 'appn-example', level: 'WARNING', destination: sink });

    // Act
    logger.info('hidden');

    // Assert
    expect(sink.lines).toEqual([]);
  });

  it('writes one readable line in text format', () => {
    // Arrange
    const sink = captureLines();
    const logger = createLogger({
      name: 'appn-example',
      level: 'INFO',
      format: 'text',
      destination: sink,
    });

    // Act
    logger.warn({ page_number: 2 }, 'Slow page');

    // Assert
    expect(sink.lines[0]).toMatch(/ WARNING appn-example Slow page page_number=2$/);
  });

  it('includes the stack trace in text format', () => {
    // Arrange
    const sink = captureLines();
    const logger = createLogger({
      name: 'appn-example',
      level: 'INFO',
      format: 'text',
      destination: sink,
    });

    // Act
    logger.error(new Error('boom'), 'Ingest failed');

    // Assert
    expect(sink.lines.join('\n')).toContain('Error: boom');
  });
});
