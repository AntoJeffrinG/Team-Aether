from datetime import datetime

from app.schemas.evidence import (
    EvidenceSummary,
    EvidenceType,
)
from app.schemas.skill import SkillState, SkillStatus
from app.services.skill_state_service import (
    SkillStateService,
)


def create_summary(
    score,
    confidence,
    count,
):

    return EvidenceSummary(
        skill_id="python",
        evidence_count=count,
        weighted_score=score,
        confidence=confidence,
        strongest_evidence_type=EvidenceType.PROJECT,
    )


def test_strong_skill():

    service = SkillStateService()

    summary = create_summary(
        score=0.85,
        confidence=0.90,
        count=3,
    )

    state = service.build_state(
        skill_id="python",
        skill_name="Python",
        summary=summary,
    )

    assert state.mastery == 0.85

    assert state.confidence == 0.90

    assert state.status == SkillStatus.STRONG


def test_proficient_skill():

    service = SkillStateService()

    summary = create_summary(
        score=0.65,
        confidence=0.80,
        count=2,
    )

    state = service.build_state(
        skill_id="python",
        skill_name="Python",
        summary=summary,
    )

    assert state.status == SkillStatus.PROFICIENT


def test_developing_skill():

    service = SkillStateService()

    summary = create_summary(
        score=0.35,
        confidence=0.80,
        count=2,
    )

    state = service.build_state(
        skill_id="python",
        skill_name="Python",
        summary=summary,
    )

    assert state.status == SkillStatus.DEVELOPING


def test_low_confidence_is_unverified():

    service = SkillStateService()

    summary = create_summary(
        score=0.90,
        confidence=0.25,
        count=1,
    )

    state = service.build_state(
        skill_id="python",
        skill_name="Python",
        summary=summary,
    )

    assert state.status == SkillStatus.UNVERIFIED


def test_skill_evolution():

    service = SkillStateService()

    previous = SkillState(
        skill_id="python",
        skill_name="Python",
        mastery=0.55,
        confidence=0.70,
        status=SkillStatus.PROFICIENT,
        evidence_count=2,
        last_evaluated=datetime.now(),
    )

    summary = create_summary(
        score=0.75,
        confidence=0.85,
        count=4,
    )

    state = service.build_state(
        skill_id="python",
        skill_name="Python",
        summary=summary,
        previous_state=previous,
    )

    assert state.previous_mastery == 0.55

    assert state.mastery_change == 0.20

    assert state.status == SkillStatus.STRONG