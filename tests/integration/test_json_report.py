import json
from pathlib import Path

from ragdoctor.core.models import AuditConfig
from ragdoctor.core.pipeline import run_audit
from ragdoctor.reports.json_report import write_json_report


def test_json_report_has_stable_top_level_shape(tmp_path) -> None:
    report = run_audit(
        AuditConfig(
            docs_path=Path("tests/fixtures/docs"),
            questions_path=Path("tests/fixtures/questions.json"),
        )
    )
    output_path = tmp_path / "report.json"

    write_json_report(report, output_path)
    payload = json.loads(output_path.read_text(encoding="utf-8"))

    assert {"overall_score", "diagnoses", "metrics", "recommendations"} <= payload.keys()
    assert {"documents", "chunks", "retrieval", "issue_counts"} <= payload["metrics"].keys()
    assert payload["diagnoses"]
    for diagnosis in payload["diagnoses"]:
        assert {"issue_type", "severity", "evidence", "recommendation"} <= diagnosis.keys()
