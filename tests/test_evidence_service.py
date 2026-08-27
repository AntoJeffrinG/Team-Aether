from datetime import datetime
import pytest
from app.schemas.evidence import (
    Evidence,
    EvidenceType,
)
from app.services.evidence_service import EvidenceService


def create_evidence(
    evidence_id,
    evidence_type,
    score,
):

    return Evidence(
        evidence_id=evidence_id,
        learner_id="user_001",
        skill_id="python",
        evidence_type=evidence_type,
        score=score,
        reliability=0.5,
        source_reference="test",
        timestamp=datetime.now(),
    )


def test_self_report_contribution():

    service = EvidenceService()

    evidence = create_evidence(
        "ev_001",
        EvidenceType.SELF_REPORT,
        0.75,
    )

    result = service.calculate_contribution(
        evidence
    )

    assert result.reliability == 0.30

    assert result.contribution == pytest.approx(0.225)


def test_project_is_stronger_than_self_report():

    service = EvidenceService()

    self_report = create_evidence(
        "ev_001",
        EvidenceType.SELF_REPORT,
        0.75,
    )

    project = create_evidence(
        "ev_002",
        EvidenceType.PROJECT,
        0.75,
    )

    self_result = service.calculate_contribution(
        self_report
    )

    project_result = service.calculate_contribution(
        project
    )

    assert (
        project_result.reliability
        > self_result.reliability
    )


def test_evidence_summary():

    service = EvidenceService()

    evidence = [
        create_evidence(
            "ev_001",
            EvidenceType.SELF_REPORT,
            0.75,
        ),
        create_evidence(
            "ev_002",
            EvidenceType.DIAGNOSTIC,
            0.80,
        ),
        create_evidence(
            "ev_003",
            EvidenceType.PROJECT,
            0.90,
        ),
    ]

    summary = service.summarize(
        evidence,
        "python",
    )

    assert summary.skill_id == "python"

    assert summary.evidence_count == 3

    assert summary.weighted_score > 0.75

    assert summary.weighted_score < 0.90

    assert summary.confidence > 0.0

    assert (
        summary.strongest_evidence_type
        == EvidenceType.PROJECT
    )