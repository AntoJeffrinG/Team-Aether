from app.schemas.skill import SkillState
from app.schemas.uncertainty import (
    SkillUncertainty,
    UncertaintyLevel,
)

from app.services.learning_path_service import (
    LearningPathService,
)


def create_skill(
    skill_id,
    skill_name,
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
    skill_id,
    uncertainty=0.50,
    confidence=0.50,
):
    return SkillUncertainty(
        skill_id=skill_id,
        uncertainty=uncertainty,
        level=UncertaintyLevel.MEDIUM,
        evidence_count=2,
        confidence=confidence,
        verification_gap=0.0,
        diagnostic_needed=False,
    )


def test_data_processing_has_python_prerequisite():

    service = LearningPathService()

    path = service.build_path(
        learner_id="user_001",
        skill_states=[
            create_skill(
                "data_processing",
                "Data Processing",
            )
        ],
        uncertainties=[
            create_uncertainty(
                "data_processing"
            )
        ],
    )

    assert (
        path.items[0].prerequisites
        == ["python"]
    )


def test_machine_learning_has_two_prerequisites():

    service = LearningPathService()

    path = service.build_path(
        learner_id="user_001",
        skill_states=[
            create_skill(
                "machine_learning",
                "Machine Learning",
            )
        ],
        uncertainties=[
            create_uncertainty(
                "machine_learning"
            )
        ],
    )

    assert (
        path.items[0].prerequisites
        == [
            "python",
            "data_processing",
        ]
    )


def test_deep_learning_has_machine_learning_prerequisite():

    service = LearningPathService()

    path = service.build_path(
        learner_id="user_001",
        skill_states=[
            create_skill(
                "deep_learning",
                "Deep Learning",
            )
        ],
        uncertainties=[
            create_uncertainty(
                "deep_learning"
            )
        ],
    )

    assert (
        "machine_learning"
        in path.items[0].prerequisites
    )


def test_python_has_no_prerequisites():

    service = LearningPathService()

    path = service.build_path(
        learner_id="user_001",
        skill_states=[
            create_skill(
                "python",
                "Python",
            )
        ],
        uncertainties=[
            create_uncertainty(
                "python"
            )
        ],
    )

    assert (
        path.items[0].prerequisites
        == []
    )