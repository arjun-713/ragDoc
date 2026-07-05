from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ragdoctor.core.models import AuditReport


def render_terminal_report(report: AuditReport) -> None:
    console = Console()
    _render_report(console, "RAGDoctor Report", report, include_retrieval=True)


def render_inspect_docs_report(report: AuditReport) -> None:
    console = Console()
    _render_report(console, "RAGDoctor Document Inspection", report, include_retrieval=False)


def _render_report(
    console: Console,
    title: str,
    report: AuditReport,
    include_retrieval: bool,
) -> None:
    document_metrics = report.metrics.get("documents", {})
    chunk_metrics = report.metrics.get("chunks", {})
    retrieval_metrics = report.metrics.get("retrieval", {})
    rag_run_metrics = report.metrics.get("rag_runs", {})

    console.print(Panel.fit(f"[bold]{title}[/bold]", border_style="cyan"))
    console.print(f"[bold]Overall health:[/bold] {report.overall_score}/100")
    console.print(f"[bold]Documents loaded:[/bold] {len(report.documents)}")
    console.print(f"[bold]Chunks created:[/bold] {len(report.chunks)}")

    if report.diagnoses:
        primary = report.diagnoses[0]
        console.print(f"[bold]Main issue:[/bold] {primary.issue_type} ({primary.severity})")
    else:
        console.print("[bold]Main issue:[/bold] No deterministic issues detected")

    _print_metrics_table(console, "Document quality", document_metrics)
    _print_metrics_table(console, "Chunk quality", chunk_metrics)
    if include_retrieval:
        _print_metrics_table(console, "Retrieval", retrieval_metrics)
    if rag_run_metrics:
        _print_metrics_table(console, "RAG run", rag_run_metrics)

    console.print("[bold]Diagnoses[/bold]")
    if report.diagnoses:
        diagnosis_table = Table(title="Diagnoses")
        diagnosis_table.add_column("Issue", style="bold")
        diagnosis_table.add_column("Severity")
        diagnosis_table.add_column("Evidence")

        for diagnosis in report.diagnoses:
            diagnosis_table.add_row(
                diagnosis.issue_type,
                diagnosis.severity,
                "\n".join(diagnosis.evidence),
            )

        console.print(diagnosis_table)
    else:
        console.print("No deterministic diagnoses.")

    console.print("[bold]Recommendations:[/bold]")
    for index, recommendation in enumerate(report.recommendations, start=1):
        console.print(f"{index}. {recommendation}")


def _print_metrics_table(console: Console, title: str, metrics: dict) -> None:
    table = Table(title=title)
    table.add_column("Metric", style="bold")
    table.add_column("Value")

    for key, value in metrics.items():
        table.add_row(key, str(value))

    console.print(table)
