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
    mastery=0.30,
    confidence=0.30,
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
    uncertainty=0.70,
    confidence=0.30,
):
    return SkillUncertainty(
        skill_id=skill_id,
        uncertainty=uncertainty,
        level=UncertaintyLevel.HIGH,
        evidence_count=2,
        confidence=confidence,
        verification_gap=0.0,
        diagnostic_needed=False,
    )


def test_prerequisite_is_ordered_before_dependent_skill():

    service = LearningPathService()

    python = create_skill(
        "python",
        "Python",
        mastery=0.30,
        confidence=0.30,
    )

    data_processing = create_skill(
        "data_processing",
        "Data Processing",
        mastery=0.20,
        confidence=0.20,
    )

    path = service.build_path(
        learner_id="user_001",
        skill_states=[
            data_processing,
            python,
        ],
        uncertainties=[
            create_uncertainty("data_processing"),
            create_uncertainty("python"),
        ],
    )

    skill_ids = [
        item.skill_id
        for item in path.items
    ]

    assert (
        skill_ids.index("python")
        < skill_ids.index("data_processing")
    )


def test_machine_learning_comes_after_its_prerequisites():

    service = LearningPathService()

    skills = [
        create_skill(
            "machine_learning",
            "Machine Learning",
        ),
        create_skill(
            "data_processing",
            "Data Processing",
        ),
        create_skill(
            "python",
            "Python",
        ),
    ]

    uncertainties = [
        create_uncertainty("machine_learning"),
        create_uncertainty("data_processing"),
        create_uncertainty("python"),
    ]

    path = service.build_path(
        learner_id="user_001",
        skill_states=skills,
        uncertainties=uncertainties,
    )

    skill_ids = [
        item.skill_id
        for item in path.items
    ]

    assert (
        skill_ids.index("python")
        < skill_ids.index("machine_learning")
    )

    assert (
        skill_ids.index("data_processing")
        < skill_ids.index("machine_learning")
    )


def test_deep_learning_comes_after_machine_learning():

    service = LearningPathService()

    skills = [
        create_skill(
            "deep_learning",
            "Deep Learning",
        ),
        create_skill(
            "machine_learning",
            "Machine Learning",
        ),
        create_skill(
            "python",
            "Python",
        ),
        create_skill(
            "data_processing",
            "Data Processing",
        ),
    ]

    uncertainties = [
        create_uncertainty("deep_learning"),
        create_uncertainty("machine_learning"),
        create_uncertainty("python"),
        create_uncertainty("data_processing"),
    ]

    path = service.build_path(
        learner_id="user_001",
        skill_states=skills,
        uncertainties=uncertainties,
    )

    skill_ids = [
        item.skill_id
        for item in path.items
    ]

    assert (
        skill_ids.index("python")
        < skill_ids.index("data_processing")
    )

    assert (
        skill_ids.index("data_processing")
        < skill_ids.index("machine_learning")
    )

    assert (
        skill_ids.index("machine_learning")
        < skill_ids.index("deep_learning")
    )


def test_missing_prerequisite_does_not_create_new_item():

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

    skill_ids = [
        item.skill_id
        for item in path.items
    ]

    assert skill_ids == [
        "machine_learning"
    ]

    assert path.items[0].prerequisites == [
        "python",
        "data_processing",
    ]