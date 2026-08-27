from datetime import datetime

from app.schemas.evidence import Evidence, EvidenceType
from app.schemas.uncertainty import UncertaintyLevel
from app.services.uncertainty_service import (
    UncertaintyService,
)


def make_evidence(
    evidence_id,
    evidence_type,
):

    return Evidence(
        evidence_id=evidence_id,
        learner_id="user_001",
        skill_id="python",
        evidence_type=evidence_type,
        score=0.8,
        reliability=0.5,
        source_reference="test",
        timestamp=datetime.now(),
    )


def test_no_evidence_is_critical():

    service = UncertaintyService()

    result = service.calculate(
        skill_id="python",
        evidence=[],
    )

    assert result.uncertainty == 1.0

    assert result.level == UncertaintyLevel.CRITICAL

    assert result.diagnostic_needed is True


def test_self_report_has_high_uncertainty():

    service = UncertaintyService()

    evidence = [
        make_evidence(
            "ev_001",
            EvidenceType.SELF_REPORT,
        )
    ]

    result = service.calculate(
        skill_id="python",
        evidence=evidence,
    )

    assert result.uncertainty > 0.70

    assert result.diagnostic_needed is True


def test_diagnostic_reduces_uncertainty():

    service = UncertaintyService()

    evidence = [
        make_evidence(
            "ev_001",
            EvidenceType.SELF_REPORT,
        ),
        make_evidence(
            "ev_002",
            EvidenceType.DIAGNOSTIC,
        ),
    ]

    result = service.calculate(
        skill_id="python",
        evidence=evidence,
    )

    assert result.uncertainty < 0.75

    assert result.verification_gap < 1.0


def test_multiple_objective_evidence_reduces_uncertainty():

    service = UncertaintyService()

    evidence = [
        make_evidence(
            "ev_001",
            EvidenceType.SELF_REPORT,
        ),
        make_evidence(
            "ev_002",
            EvidenceType.DIAGNOSTIC,
        ),
        make_evidence(
            "ev_003",
            EvidenceType.PROJECT,
        ),
    ]

    result = service.calculate(
        skill_id="python",
        evidence=evidence,
    )

    assert result.uncertainty < 0.50

    assert result.diagnostic_needed is False


def test_different_evidence_types_improve_certainty():

    service = UncertaintyService()

    repeated_self_reports = [
        make_evidence(
            "ev_001",
            EvidenceType.SELF_REPORT,
        ),
        make_evidence(
            "ev_002",
            EvidenceType.SELF_REPORT,
        ),
        make_evidence(
            "ev_003",
            EvidenceType.SELF_REPORT,
        ),
    ]

    diverse_evidence = [
        make_evidence(
            "ev_004",
            EvidenceType.SELF_REPORT,
        ),
        make_evidence(
            "ev_005",
            EvidenceType.DIAGNOSTIC,
        ),
        make_evidence(
            "ev_006",
            EvidenceType.PROJECT,
        ),
    ]

    repeated_result = service.calculate(
        "python",
        repeated_self_reports,
    )

    diverse_result = service.calculate(
        "python",
        diverse_evidence,
    )

    assert (
        diverse_result.uncertainty
        < repeated_result.uncertainty
    )