from pathlib import Path
from typing import Annotated

import typer

from ragdoctor.core.models import AuditConfig
from ragdoctor.core.pipeline import run_audit
from ragdoctor.reports.json_report import write_json_report
from ragdoctor.reports.terminal import render_terminal_report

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


if __name__ == "__main__":  # pragma: no cover
    app()
