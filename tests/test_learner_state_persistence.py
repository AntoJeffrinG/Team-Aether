from app.repositories.in_memory_learner_state_repository import (
    InMemoryLearnerStateRepository,
)

from app.schemas.answer import AnswerEvaluation
from app.services.learner_update_service import (
    LearnerUpdateService,
)


def create_evaluation(
    question_id: str,
    score: float,
) -> AnswerEvaluation:

    return AnswerEvaluation(
        question_id=question_id,
        learner_id="user_001",
        skill_id="python",
        correctness=1,
        reasoning_quality=score,
        concepts_demonstrated=[
            "function",
            "dictionary",
            "iteration",
        ],
        misconceptions=[],
        evaluation_level="strong",
        confidence=0.95,
        evidence_score=score,
        explanation="Strong understanding.",
    )


def test_first_diagnostic_is_persisted():

    repository = (
        InMemoryLearnerStateRepository()
    )

    service = LearnerUpdateService(
        repository=repository
    )

    evaluation = create_evaluation(
        question_id="python_001",
        score=0.80,
    )

    (
        evidence,
        skill_state,
        uncertainty,
    ) = service.update_from_diagnostic(
        evaluation=evaluation,
    )

    stored_evidence = repository.get_evidence(
        "user_001"
    )

    assert len(stored_evidence) == 1

    assert (
        stored_evidence[0].evidence_id
        == evidence.evidence_id
    )

    stored_state = repository.get_skill_state(
        "user_001",
        "python",
    )

    assert stored_state is not None

    assert (
        stored_state.mastery
        == skill_state.mastery
    )


def test_second_diagnostic_uses_previous_evidence():

    repository = (
        InMemoryLearnerStateRepository()
    )

    service = LearnerUpdateService(
        repository=repository
    )

    # ------------------------------------------
    # FIRST ANSWER
    # ------------------------------------------

    first_evaluation = create_evaluation(
        question_id="python_001",
        score=0.80,
    )

    service.update_from_diagnostic(
        evaluation=first_evaluation,
    )

    # ------------------------------------------
    # SECOND ANSWER
    # ------------------------------------------

    second_evaluation = create_evaluation(
        question_id="python_002",
        score=0.90,
    )

    (
        second_evidence,
        second_skill_state,
        second_uncertainty,
    ) = service.update_from_diagnostic(
        evaluation=second_evaluation,
    )

    # ------------------------------------------
    # VERIFY ACCUMULATION
    # ------------------------------------------

    stored_evidence = repository.get_evidence(
        "user_001"
    )

    assert len(stored_evidence) == 2

    assert (
        stored_evidence[0].source_reference
        == "python_001"
    )

    assert (
        stored_evidence[1].source_reference
        == "python_002"
    )

    assert (
        second_evidence.source_reference
        == "python_002"
    )

    assert (
        second_skill_state.evidence_count
        == 2
    )

    assert (
        second_uncertainty.evidence_count
        == 2
    )


def test_skill_state_is_retrieved_from_repository():

    repository = (
        InMemoryLearnerStateRepository()
    )

    service = LearnerUpdateService(
        repository=repository
    )

    first_evaluation = create_evaluation(
        question_id="python_001",
        score=0.70,
    )

    (
        _,
        first_state,
        _,
    ) = service.update_from_diagnostic(
        evaluation=first_evaluation,
    )

    stored_state = repository.get_skill_state(
        "user_001",
        "python",
    )

    assert stored_state is not None

    assert (
        stored_state.mastery
        == first_state.mastery
    )

    # ------------------------------------------
    # SECOND ANSWER
    # ------------------------------------------

    second_evaluation = create_evaluation(
        question_id="python_002",
        score=0.95,
    )

    (
        _,
        second_state,
        _,
    ) = service.update_from_diagnostic(
        evaluation=second_evaluation,
    )

    assert (
        second_state.evidence_count
        == 2
    )

    assert (
        second_state.previous_mastery
        == first_state.mastery
    )