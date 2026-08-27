from app.schemas.answer import (
    AnswerEvaluation,
    EvaluationLevel,
)

from app.schemas.evidence import EvidenceType

from app.services.learner_update_service import (
    LearnerUpdateService,
)


def create_evaluation():

    return AnswerEvaluation(
        question_id="python_002",
        learner_id="user_001",
        skill_id="python",

        correctness=0.90,

        reasoning_quality=0.85,

        concepts_demonstrated=[
            "dictionary",
            "iteration",
            "function",
        ],

        misconceptions=[],

        evaluation_level=(
            EvaluationLevel.STRONG
        ),

        confidence=0.90,

        evidence_score=0.89,

        explanation=(
            "The learner demonstrates "
            "strong Python understanding."
        ),
    )


def test_diagnostic_updates_learner():

    service = LearnerUpdateService()

    (
        evidence,
        skill_state,
        uncertainty,
    ) = service.update_from_diagnostic(
        evaluation=create_evaluation(),
        existing_evidence=[],
    )

    assert (
        evidence.evidence_type
        == EvidenceType.DIAGNOSTIC
    )

    assert evidence.skill_id == "python"

    assert skill_state.skill_id == "python"

    assert skill_state.evidence_count == 1

    assert uncertainty.skill_id == "python"

    assert uncertainty.evidence_count == 1


def test_new_diagnostic_becomes_objective_evidence():

    service = LearnerUpdateService()

    (
        evidence,
        skill_state,
        uncertainty,
    ) = service.update_from_diagnostic(
        evaluation=create_evaluation(),
        existing_evidence=[],
    )

    # Diagnostic evidence is classified as
    # objective evidence by UncertaintyService.

    assert uncertainty.verification_gap == 0.5

    assert uncertainty.diagnostic_needed is True


def test_previous_skill_state_is_preserved():

    service = LearnerUpdateService()

    previous_state = None

    (
        evidence,
        skill_state,
        uncertainty,
    ) = service.update_from_diagnostic(
        evaluation=create_evaluation(),
        existing_evidence=[],
        previous_skill_state=previous_state,
    )

    assert (
        skill_state.previous_mastery
        is None
    )

    assert (
        skill_state.mastery_change
        == 0.0
    )


def test_existing_evidence_is_combined():

    service = LearnerUpdateService()

    evaluation = create_evaluation()

    first_evidence, _, _ = (
        service.update_from_diagnostic(
            evaluation=evaluation,
            existing_evidence=[],
        )
    )

    (
        second_evidence,
        skill_state,
        uncertainty,
    ) = service.update_from_diagnostic(
        evaluation=evaluation,
        existing_evidence=[
            first_evidence
        ],
    )

    assert (
        skill_state.evidence_count
        == 2
    )

    assert (
        uncertainty.evidence_count
        == 2
    )