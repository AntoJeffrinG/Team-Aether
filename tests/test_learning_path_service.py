from app.schemas.skill import SkillState
from app.schemas.uncertainty import (
    SkillUncertainty,
    UncertaintyLevel,
)

from app.services.learning_path_service import (
    LearningPathService,
)


def create_skill(
    skill_id="python",
    skill_name="Python",
    mastery=0.50,
    confidence=0.50,
):
    return SkillState(
        skill_id=skill_id,
        skill_name=skill_name,
        mastery=mastery,
        confidence=confidence,
        status="developing",
        evidence_count=2,
        last_evaluated=None,
        previous_mastery=None,
        mastery_change=0.0,
        evidence_types=["diagnostic"],
    )


def create_uncertainty(
    skill_id="python",
    uncertainty=0.50,
    evidence_count=2,
    confidence=0.50,
):
    return SkillUncertainty(
        skill_id=skill_id,
        uncertainty=uncertainty,
        level=(
            UncertaintyLevel.MEDIUM
        ),
        evidence_count=evidence_count,
        confidence=confidence,
        verification_gap=0.0,
        diagnostic_needed=False,
    )


def test_empty_skill_state_produces_empty_path():

    service = LearningPathService()

    path = service.build_path(
        learner_id="user_001",
        skill_states=[],
        uncertainties=[],
    )

    assert path.learner_id == "user_001"
    assert path.items == []
    assert path.total_estimated_time_minutes == 0


def test_weak_skill_gets_high_priority():

    service = LearningPathService()

    skill = create_skill(
        mastery=0.20,
        confidence=0.40,
    )

    uncertainty = create_uncertainty(
        uncertainty=0.70,
        confidence=0.30,
    )

    path = service.build_path(
        learner_id="user_001",
        skill_states=[skill],
        uncertainties=[uncertainty],
    )

    assert len(path.items) == 1

    assert path.items[0].skill_id == "python"

    assert path.items[0].priority > 0.60


def test_high_uncertainty_increases_priority():

    service = LearningPathService()

    skill = create_skill(
        mastery=0.60,
        confidence=0.50,
    )

    high_uncertainty = create_uncertainty(
        uncertainty=0.90,
        confidence=0.10,
    )

    low_uncertainty = create_uncertainty(
        uncertainty=0.10,
        confidence=0.90,
    )

    high_path = service.build_path(
        learner_id="user_001",
        skill_states=[skill],
        uncertainties=[high_uncertainty],
    )

    low_path = service.build_path(
        learner_id="user_001",
        skill_states=[skill],
        uncertainties=[low_uncertainty],
    )

    assert (
        high_path.items[0].priority
        > low_path.items[0].priority
    )


def test_mastered_confident_skill_is_skipped():

    service = LearningPathService()

    skill = create_skill(
        mastery=0.90,
        confidence=0.90,
    )

    uncertainty = create_uncertainty(
        uncertainty=0.10,
        confidence=0.90,
    )

    path = service.build_path(
        learner_id="user_001",
        skill_states=[skill],
        uncertainties=[uncertainty],
    )

    assert path.items == []
    assert path.total_estimated_time_minutes == 0


def test_multiple_skills_are_sorted_by_priority():

    service = LearningPathService()

    weak_skill = create_skill(
        skill_id="python",
        skill_name="Python",
        mastery=0.20,
        confidence=0.30,
    )

    strong_skill = create_skill(
        skill_id="sql",
        skill_name="SQL",
        mastery=0.70,
        confidence=0.80,
    )

    weak_uncertainty = create_uncertainty(
        skill_id="python",
        uncertainty=0.80,
        confidence=0.20,
    )

    strong_uncertainty = create_uncertainty(
        skill_id="sql",
        uncertainty=0.20,
        confidence=0.80,
    )

    path = service.build_path(
        learner_id="user_001",
        skill_states=[
            strong_skill,
            weak_skill,
        ],
        uncertainties=[
            strong_uncertainty,
            weak_uncertainty,
        ],
    )

    assert len(path.items) == 2

    assert (
        path.items[0].skill_id
        == "python"
    )

    assert (
        path.items[0].priority
        >= path.items[1].priority
    )


def test_total_estimated_time_is_calculated():

    service = LearningPathService()

    skill_one = create_skill(
        skill_id="python",
        skill_name="Python",
        mastery=0.20,
        confidence=0.30,
    )

    skill_two = create_skill(
        skill_id="sql",
        skill_name="SQL",
        mastery=0.40,
        confidence=0.40,
    )

    uncertainty_one = create_uncertainty(
        skill_id="python",
        uncertainty=0.70,
        confidence=0.30,
    )

    uncertainty_two = create_uncertainty(
        skill_id="sql",
        uncertainty=0.60,
        confidence=0.40,
    )

    path = service.build_path(
        learner_id="user_001",
        skill_states=[
            skill_one,
            skill_two,
        ],
        uncertainties=[
            uncertainty_one,
            uncertainty_two,
        ],
    )

    expected_time = sum(
        item.estimated_time_minutes
        for item in path.items
    )

    assert (
        path.total_estimated_time_minutes
        == expected_time
    )