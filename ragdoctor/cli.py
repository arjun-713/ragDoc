from pathlib import Path
from typing import Annotated

import typer

from ragdoctor.core.config import build_audit_config, build_inspect_config
from ragdoctor.core.models import AuditConfig
from ragdoctor.core.pipeline import run_audit, run_inspect_docs
from ragdoctor.reports.json_report import write_json_report
from ragdoctor.reports.terminal import render_inspect_docs_report, render_terminal_report

app = typer.Typer(help="Local-first diagnosis CLI for RAG pipelines.")


@app.callback()
def main() -> None:
    """RAGDoctor command group."""


@app.command()
def audit(
    docs_path: Annotated[
        Path | None,
        typer.Argument(file_okay=False, readable=True),
    ] = None,
    questions: Annotated[
        Path | None,
        typer.Option(
            "--questions",
            "-q",
            dir_okay=False,
            readable=True,
            help="Path to eval questions JSON.",
        ),
    ] = None,
    config: Annotated[
        Path | None,
        typer.Option(
            "--config",
            "-c",
            exists=True,
            dir_okay=False,
            readable=True,
            help="Path to ragdoctor.yml.",
        ),
    ] = None,
    runs: Annotated[
        Path | None,
        typer.Option(
            "--runs",
            "-r",
            dir_okay=False,
            readable=True,
            help="Path to actual RAG run JSON.",
        ),
    ] = None,
    output: Annotated[
        Path | None,
        typer.Option(
            "--output",
            "-o",
            dir_okay=False,
            help="Optional path for a JSON audit report.",
        ),
    ] = None,
    chunk_size: Annotated[
        int | None,
        typer.Option("--chunk-size", help="Override chunk size from config/defaults."),
    ] = None,
    chunk_overlap: Annotated[
        int | None,
        typer.Option("--chunk-overlap", help="Override chunk overlap from config/defaults."),
    ] = None,
) -> None:
    """Audit a document folder against eval questions."""
    audit_config, config_output = _build_audit_config_or_exit(
        docs_path,
        questions,
        config,
        runs,
        chunk_size,
        chunk_overlap,
    )
    report = run_audit(audit_config)
    render_terminal_report(report)
    report_output = output or config_output
    if report_output is not None:
        write_json_report(report, report_output)
        typer.echo(f"JSON report written to {report_output}")


@app.command("inspect-docs")
def inspect_docs(
    docs_path: Annotated[
        Path | None,
        typer.Argument(file_okay=False, readable=True),
    ] = None,
    config: Annotated[
        Path | None,
        typer.Option(
            "--config",
            "-c",
            exists=True,
            dir_okay=False,
            readable=True,
            help="Path to ragdoctor.yml.",
        ),
    ] = None,
    output: Annotated[
        Path | None,
        typer.Option(
            "--output",
            "-o",
            dir_okay=False,
            help="Optional path for a JSON document inspection report.",
        ),
    ] = None,
    chunk_size: Annotated[
        int | None,
        typer.Option("--chunk-size", help="Override chunk size from config/defaults."),
    ] = None,
    chunk_overlap: Annotated[
        int | None,
        typer.Option("--chunk-overlap", help="Override chunk overlap from config/defaults."),
    ] = None,
) -> None:
    """Inspect document and chunk quality without eval questions."""
    inspect_config, config_output = _build_inspect_config_or_exit(
        docs_path,
        config,
        chunk_size,
        chunk_overlap,
    )
    report = run_inspect_docs(inspect_config)
    render_inspect_docs_report(report)
    report_output = output or config_output
    if report_output is not None:
        write_json_report(report, report_output)
        typer.echo(f"JSON report written to {report_output}")


def _build_audit_config_or_exit(
    docs_path: Path | None,
    questions_path: Path | None,
    config_path: Path | None,
    runs_path: Path | None,
    chunk_size: int | None,
    chunk_overlap: int | None,
) -> tuple[AuditConfig, Path | None]:
    try:
        return build_audit_config(
            docs_path=docs_path,
            questions_path=questions_path,
            config_path=config_path,
            runs_path=runs_path,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
    except ValueError as error:
        raise typer.BadParameter(str(error)) from error


def _build_inspect_config_or_exit(
    docs_path: Path | None,
    config_path: Path | None,
    chunk_size: int | None,
    chunk_overlap: int | None,
) -> tuple[AuditConfig, Path | None]:
    try:
        return build_inspect_config(
            docs_path=docs_path,
            config_path=config_path,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
    except ValueError as error:
        raise typer.BadParameter(str(error)) from error


if __name__ == "__main__":  # pragma: no cover
    app()
