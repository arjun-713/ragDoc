from pathlib import Path

import typer

from ragdoctor.core.models import AuditConfig
from ragdoctor.core.pipeline import run_audit
from ragdoctor.reports.terminal import render_terminal_report

app = typer.Typer(help="Local-first diagnosis CLI for RAG pipelines.")


@app.callback()
def main() -> None:
    """RAGDoctor command group."""


@app.command()
def audit(
    docs_path: Path = typer.Argument(..., exists=True, file_okay=False, readable=True),
    questions: Path = typer.Option(
        ...,
        "--questions",
        "-q",
        exists=True,
        dir_okay=False,
        readable=True,
        help="Path to eval questions JSON.",
    ),
) -> None:
    """Audit a document folder against eval questions."""
    config = AuditConfig(docs_path=docs_path, questions_path=questions)
    report = run_audit(config)
    render_terminal_report(report)


if __name__ == "__main__":
    app()
