/**
 * Error types for this package.
 *
 * Every error carries the context needed to act on it. `cause` is populated so
 * the original failure is not lost (§3.7).
 */

/** Base class for every error this package throws. */
export class AppnError extends Error {
  constructor(message: string, options?: { cause?: unknown }) {
    super(message, options);
    this.name = new.target.name;
  }
}

/** An upstream source returned a malformed or error response. */
export class IngestError extends AppnError {
  constructor(
    readonly endpoint: string,
    reason: string,
    options?: { cause?: unknown },
  ) {
    super(`Ingest from ${endpoint} failed: ${reason}`, options);
  }
}

/** A reference code did not match the expected format. */
export class InvalidReferenceCodeError extends AppnError {
  constructor(readonly value: string) {
    super(`Not a valid reference code: ${JSON.stringify(value)}`);
  }
}

/** Configuration is missing, malformed, or invalid. Raised at startup (§3.7). */
export class ConfigurationError extends AppnError {}

/** A measurement failed validation: out of range, malformed, or incomplete. */
export class InvalidMeasurementError extends AppnError {
  constructor(
    readonly rowNumber: number,
    readonly reason: string,
  ) {
    super(`Row ${String(rowNumber)}: ${reason}`);
  }
}
