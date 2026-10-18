"""Tests for :mod:`appn_example.cli`.

These test the CLI layer only: argument handling, exit codes and messages. The
upstream fetch is replaced, so no network is involved; the end-to-end path is
covered by ``tests/integration``.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from typer.testing import CliRunner

from appn_example import cli
from appn_example.errors import IngestError
from appn_example.ingest import SourceRecord

runner = CliRunner()


def _fake_records(*_args: object, **_kwargs: object) -> Iterator[SourceRecord]:
    yield SourceRecord("APN-000001", "2026-01-05T00:00:00Z", "a")
    yield SourceRecord("APN-000002", "2026-01-06T00:00:00Z", "b")


def _failing_records(*_args: object, **_kwargs: object) -> Iterator[SourceRecord]:
    raise IngestError("https://catalogue.invalid", "HTTP 503")


def test_ingest_writes_records_and_reports_count(
    monkeypatch: pytest.MonkeyPatch,
    config_file: Path,
    secret_environment: dict[str, str],
    tmp_path: Path,
) -> None:
    # Arrange
    monkeypatch.setattr(cli, "fetch_records", _fake_records)
    output = tmp_path / "records.tsv"

    # Act
    result = runner.invoke(
        cli.app,
        ["--config", str(config_file), "--output", str(output)],
        env=secret_environment,
    )

    # Assert
    assert result.exit_code == 0, result.output
    assert "2 records written" in result.stdout
    assert output.read_text(encoding="utf-8").splitlines() == [
        "APN-000001\t2026-01-05T00:00:00Z",
        "APN-000002\t2026-01-06T00:00:00Z",
    ]


def test_dry_run_writes_nothing(
    monkeypatch: pytest.MonkeyPatch,
    config_file: Path,
    secret_environment: dict[str, str],
    tmp_path: Path,
) -> None:
    # Arrange
    monkeypatch.setattr(cli, "fetch_records", _fake_records)
    output = tmp_path / "records.tsv"

    # Act
    result = runner.invoke(
        cli.app,
        ["--config", str(config_file), "--output", str(output), "--dry-run"],
        env=secret_environment,
    )

    # Assert
    assert result.exit_code == 0, result.output
    assert "2 records (dry run" in result.stdout
    assert not output.exists()


def test_configuration_error_exits_with_code_2(
    config_file: Path, tmp_path: Path
) -> None:
    # Act — no token in the environment.
    result = runner.invoke(
        cli.app,
        ["--config", str(config_file), "--output", str(tmp_path / "out.tsv")],
        env={"APPN_EXAMPLE__UPSTREAM__API_TOKEN": ""},
    )

    # Assert — exit code and message tell the user what to fix (§3.7).
    assert result.exit_code == cli.EXIT_CONFIGURATION_ERROR
    assert "Configuration error" in result.output


def test_upstream_failure_exits_with_code_1(
    monkeypatch: pytest.MonkeyPatch,
    config_file: Path,
    secret_environment: dict[str, str],
    tmp_path: Path,
) -> None:
    # Arrange
    monkeypatch.setattr(cli, "fetch_records", _failing_records)

    # Act
    result = runner.invoke(
        cli.app,
        ["--config", str(config_file), "--output", str(tmp_path / "out.tsv")],
        env=secret_environment,
    )

    # Assert
    assert result.exit_code == cli.EXIT_RUNTIME_ERROR
    assert "HTTP 503" in result.output
