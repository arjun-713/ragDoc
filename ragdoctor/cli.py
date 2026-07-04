from pathlib import Path
from typing import Annotated

import typer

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
    docs_path: Annotated[Path, typer.Argument(exists=True, file_okay=False, readable=True)],
    questions: Annotated[
        Path,
        typer.Option(
            "--questions",
            "-q",
            exists=True,
            dir_okay=False,
            readable=True,
            help="Path to eval questions JSON.",
        ),
    ],
    output: Annotated[
        Path | None,
        typer.Option(
            "--output",
            "-o",
            dir_okay=False,
            help="Optional path for a JSON audit report.",
        ),
    ] = None,
) -> None:
    """Audit a document folder against eval questions."""
    config = AuditConfig(docs_path=docs_path, questions_path=questions)
    report = run_audit(config)
    render_terminal_report(report)
    if output is not None:
        write_json_report(report, output)
        typer.echo(f"JSON report written to {output}")


@app.command("inspect-docs")
def inspect_docs(
    docs_path: Annotated[Path, typer.Argument(exists=True, file_okay=False, readable=True)],
    output: Annotated[
        Path | None,
        typer.Option(
            "--output",
            "-o",
            dir_okay=False,
            help="Optional path for a JSON document inspection report.",
        ),
    ] = None,
) -> None:
    """Inspect document and chunk quality without eval questions."""
    config = AuditConfig(docs_path=docs_path, questions_path=Path(""))
    report = run_inspect_docs(config)
    render_inspect_docs_report(report)
    if output is not None:
        write_json_report(report, output)
        typer.echo(f"JSON report written to {output}")


if __name__ == "__main__":  # pragma: no cover
    app()
