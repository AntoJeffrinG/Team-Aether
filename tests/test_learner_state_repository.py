from datetime import datetime, timezone

from app.repositories.in_memory_learner_state_repository import (
    InMemoryLearnerStateRepository,
)
from app.schemas.evidence import (
    Evidence,
    EvidenceType,
)
from app.schemas.skill import SkillState
from app.schemas.uncertainty import (
    SkillUncertainty,
)


def create_evidence(
    evidence_id: str = "ev_001",
    learner_id: str = "user_001",
    skill_id: str = "python",
) -> Evidence:

    return Evidence(
        evidence_id=evidence_id,
        learner_id=learner_id,
        skill_id=skill_id,
        evidence_type=EvidenceType.DIAGNOSTIC,
        score=0.90,
        reliability=0.70,
        source_reference="python_001",
        timestamp=datetime.now(timezone.utc),
        metadata={},
    )


def create_skill_state() -> SkillState:

    return SkillState(
        skill_id="python",
        skill_name="Python",
        mastery=0.80,
        confidence=0.70,
        status="unverified",
        evidence_count=1,
        last_evaluated=datetime.now(),
        previous_mastery=None,
        mastery_change=0.0,
        evidence_types=["diagnostic"],
    )


def create_uncertainty() -> SkillUncertainty:

    return SkillUncertainty(
        skill_id="python",
        uncertainty=0.30,
        level="medium",
        evidence_count=1,
        confidence=0.70,
        verification_gap=0.20,
        diagnostic_needed=True,
    )


def test_repository_starts_empty():

    repository = (
        InMemoryLearnerStateRepository()
    )

    assert repository.get_evidence(
        "user_001"
    ) == []

    assert repository.get_skill_state(
        "user_001",
        "python",
    ) is None

    assert repository.get_uncertainty(
        "user_001",
        "python",
    ) is None


def test_repository_stores_evidence():

    repository = (
        InMemoryLearnerStateRepository()
    )

    evidence = create_evidence()

    repository.save_evidence(evidence)

    result = repository.get_evidence(
        "user_001"
    )

    assert len(result) == 1
    assert result[0].evidence_id == "ev_001"
    assert result[0].skill_id == "python"


def test_repository_accumulates_evidence():

    repository = (
        InMemoryLearnerStateRepository()
    )

    first = create_evidence(
        evidence_id="ev_001"
    )

    second = create_evidence(
        evidence_id="ev_002"
    )

    repository.save_evidence(first)
    repository.save_evidence(second)

    result = repository.get_evidence(
        "user_001"
    )

    assert len(result) == 2
    assert result[0].evidence_id == "ev_001"
    assert result[1].evidence_id == "ev_002"


def test_repository_stores_skill_state():

    repository = (
        InMemoryLearnerStateRepository()
    )

    state = create_skill_state()

    repository.save_skill_state(
        "user_001",
        state,
    )

    result = repository.get_skill_state(
        "user_001",
        "python",
    )

    assert result is not None
    assert result.skill_id == "python"
    assert result.mastery == 0.80


def test_repository_updates_skill_state():

    repository = (
        InMemoryLearnerStateRepository()
    )

    first_state = create_skill_state()

    repository.save_skill_state(
        "user_001",
        first_state,
    )

    updated_state = first_state.model_copy(
        update={
            "mastery": 0.92,
            "confidence": 0.85,
        }
    )

    repository.save_skill_state(
        "user_001",
        updated_state,
    )

    result = repository.get_skill_state(
        "user_001",
        "python",
    )

    assert result.mastery == 0.92
    assert result.confidence == 0.85


def test_repository_stores_uncertainty():

    repository = (
        InMemoryLearnerStateRepository()
    )

    uncertainty = create_uncertainty()

    repository.save_uncertainty(
        "user_001",
        uncertainty,
    )

    result = repository.get_uncertainty(
        "user_001",
        "python",
    )

    assert result is not None
    assert result.skill_id == "python"
    assert result.uncertainty == 0.30


def test_repository_keeps_learners_separate():

    repository = (
        InMemoryLearnerStateRepository()
    )

    user_one = create_evidence(
        evidence_id="ev_001",
        learner_id="user_001",
    )

    user_two = create_evidence(
        evidence_id="ev_002",
        learner_id="user_002",
    )

    repository.save_evidence(user_one)
    repository.save_evidence(user_two)

    assert len(
        repository.get_evidence("user_001")
    ) == 1

    assert len(
        repository.get_evidence("user_002")
    ) == 1

    assert (
        repository.get_evidence("user_001")[0]
        .evidence_id
        == "ev_001"
    )

    assert (
        repository.get_evidence("user_002")[0]
        .evidence_id
        == "ev_002"
    )