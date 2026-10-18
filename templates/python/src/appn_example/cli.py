"""Command-line entry point.

CLIs use ``argparse`` or ``typer``, never hand-rolled ``sys.argv`` parsing
(§4.2). Keep this layer thin: load configuration, configure logging, call into
the library, translate exceptions into exit codes. Business logic lives in
modules that are importable and testable without a subprocess.
"""

from __future__ import annotations

import logging
import uuid
from collections.abc import Iterable
from pathlib import Path
from typing import Annotated

import typer

from appn_example.config import load_settings
from appn_example.errors import APPNError
from appn_example.ingest import SourceRecord, fetch_records
from appn_example.structured_logging import configure_logging, log_context

app = typer.Typer(
    name="appn-example",
    help="{{One line describing what this CLI does.}}",
    no_args_is_help=True,
    add_completion=False,
)

logger = logging.getLogger(__name__)

EXIT_CONFIGURATION_ERROR = 2
EXIT_RUNTIME_ERROR = 1


@app.command()
def ingest(
    output_path: Annotated[
        Path,
        typer.Option("--output", "-o", help="Where to write the fetched records."),
    ],
    config_path: Annotated[
        Path | None,
        typer.Option(
            "--config",
            "-c",
            help="YAML config file. Defaults to $APPN_EXAMPLE_CONFIG, then config/config.yaml.",
        ),
    ] = None,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Fetch and count records without writing."),
    ] = False,
) -> None:
    """Fetch every record from the configured upstream catalogue."""
    try:
        settings = load_settings(config_path)
    except APPNError as exc:
        # Configuration problems are the user's to fix; a stack trace is noise.
        typer.secho(f"Configuration error: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(EXIT_CONFIGURATION_ERROR) from exc

    configure_logging(settings.app.log_level, settings.app.log_format)
    upstream = settings.upstream

    # Every line logged during this run carries the same run_id (§3.7).
    with log_context(
        service=settings.app.name,
        environment=settings.app.environment,
        run_id=uuid.uuid4().hex,
    ):
        logger.info("Ingest started", extra={"dry_run": dry_run})
        try:
            records = fetch_records(
                upstream.endpoint,
                upstream.page_size,
                timeout=upstream.timeout_seconds,
                api_token=upstream.api_token.get_secret_value(),
            )
            record_count = (
                sum(1 for _ in records)
                if dry_run
                else _write_records(records, output_path)
            )
        except APPNError as exc:
            logger.exception("Ingest failed")
            typer.secho(str(exc), fg=typer.colors.RED, err=True)
            raise typer.Exit(EXIT_RUNTIME_ERROR) from exc

        logger.info("Ingest finished", extra={"record_count": record_count})

    suffix = " (dry run, nothing written)" if dry_run else f" written to {output_path}"
    typer.echo(f"{record_count} records{suffix}")


def _write_records(records: Iterable[SourceRecord], output_path: Path) -> int:
    """Write records as TSV and return how many were written.

    Args:
        records: Records to write, consumed lazily.
        output_path: Destination file, overwritten if it exists.

    Returns:
        The number of records written.
    """
    written = 0
    # Context managers for all resources (§4.2); pathlib, never os.path.
    with output_path.open("w", encoding="utf-8") as sink:
        for record in records:
            sink.write(f"{record.identifier}\t{record.updated_at}\n")
            written += 1
    return written


if __name__ == "__main__":
    app()
