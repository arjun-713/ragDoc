from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ragdoctor.core.models import AuditReport


def render_terminal_report(report: AuditReport) -> None:
    console = Console()
    chunk_metrics = report.metrics.get("chunks", {})

    console.print(Panel.fit("[bold]RAGDoctor Report[/bold]", border_style="cyan"))
    console.print(f"[bold]Overall health:[/bold] {report.overall_score}/100")
    console.print(f"[bold]Documents loaded:[/bold] {len(report.documents)}")
    console.print(f"[bold]Chunks created:[/bold] {len(report.chunks)}")

    table = Table(title="Chunk statistics")
    table.add_column("Metric", style="bold")
    table.add_column("Value")

    for key, value in chunk_metrics.items():
        table.add_row(key, str(value))

    console.print(table)

    console.print("[bold]Recommended next steps:[/bold]")
    for index, recommendation in enumerate(report.recommendations, start=1):
        console.print(f"{index}. {recommendation}")

