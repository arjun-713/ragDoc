from ragdoctor.core.models import Diagnosis
from ragdoctor.core.pipeline import _recommend_from_diagnoses, _score_from_diagnoses


def test_score_from_diagnoses_uses_default_penalty_for_unknown_severity() -> None:
    score = _score_from_diagnoses(
        [
            Diagnosis(
                issue_type="UNKNOWN",
                severity="unexpected",
                evidence=[],
                recommendation="Investigate the unknown issue.",
            )
        ]
    )

    assert score == 92


def test_recommendations_are_deduplicated_and_defaulted() -> None:
    diagnoses = [
        Diagnosis(
            issue_type="MISSING_METADATA",
            severity="medium",
            evidence=[],
            recommendation="Add metadata.",
        ),
        Diagnosis(
            issue_type="MISSING_METADATA",
            severity="medium",
            evidence=[],
            recommendation="Add metadata.",
        ),
    ]

    assert _recommend_from_diagnoses(diagnoses) == ["Add metadata."]
    assert _recommend_from_diagnoses([]) == [
        "Next step: add PDF loading and heading-aware chunking."
    ]
