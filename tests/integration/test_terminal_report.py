from ragdoctor.core.models import AuditReport, Diagnosis
from ragdoctor.reports.terminal import render_inspect_docs_report, render_terminal_report


def test_terminal_report_renders_no_diagnosis_path(capsys) -> None:
    report = AuditReport(
        overall_score=100,
        metrics={
            "documents": {"document_count": 0},
            "chunks": {"chunk_count": 0},
            "retrieval": {"question_count": 0},
        },
        recommendations=["Next step: add fixtures."],
    )

    render_terminal_report(report)

    output = capsys.readouterr().out
    assert "No deterministic issues detected" in output
    assert "No deterministic diagnoses." in output


def test_terminal_report_renders_diagnosis_table(capsys) -> None:
    report = AuditReport(
        overall_score=75,
        diagnoses=[
            Diagnosis(
                issue_type="RETRIEVAL_MISS",
                severity="high",
                evidence=["Expected evidence was not retrieved."],
                recommendation="Increase retrieval depth.",
            )
        ],
        metrics={
            "documents": {"document_count": 1},
            "chunks": {"chunk_count": 1},
            "retrieval": {"question_count": 1},
        },
        recommendations=["Increase retrieval depth."],
    )

    render_terminal_report(report)

    output = capsys.readouterr().out
    assert "RETRIEVAL_MISS" in output
    assert "Expected evidence was not retrieved." in output


def test_inspect_docs_report_omits_retrieval_section(capsys) -> None:
    report = AuditReport(
        overall_score=100,
        metrics={
            "documents": {"document_count": 1},
            "chunks": {"chunk_count": 1},
        },
        recommendations=["Add eval questions when ready."],
    )

    render_inspect_docs_report(report)

    output = capsys.readouterr().out
    assert "RAGDoctor Document Inspection" in output
    assert "Document quality" in output
    assert "Chunk quality" in output
    assert "Retrieval" not in output
