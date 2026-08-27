from app.schemas.answer import (
    AnswerEvaluation,
    EvaluationLevel,
)

from app.services.answer_evidence_adapter import (
    AnswerEvidenceAdapter,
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

        evaluation_level=EvaluationLevel.STRONG,

        confidence=0.90,

        evidence_score=0.89,

        explanation=(
            "The answer demonstrates strong "
            "understanding of the skill."
        ),
    )


def test_answer_is_converted_to_evidence():

    adapter = AnswerEvidenceAdapter()

    evaluation = create_evaluation()

    evidence = adapter.convert(
        evaluation
    )

    assert evidence.learner_id == "user_001"

    assert evidence.skill_id == "python"

    assert (
        evidence.evidence_type.value
        == "diagnostic"
    )

    assert evidence.score == 0.89


def test_diagnostic_evidence_has_higher_reliability():

    adapter = AnswerEvidenceAdapter()

    evaluation = create_evaluation()

    evidence = adapter.convert(
        evaluation
    )

    assert evidence.reliability > 0.30

    assert evidence.reliability == 0.675


def test_evaluation_metadata_is_preserved():

    adapter = AnswerEvidenceAdapter()

    evaluation = create_evaluation()

    evidence = adapter.convert(
        evaluation
    )

    assert (
        evidence.metadata["correctness"]
        == 0.90
    )

    assert (
        "dictionary"
        in evidence.metadata[
            "concepts_demonstrated"
        ]
    )

    assert (
        evidence.metadata[
            "evaluation_level"
        ]
        == "strong"
    )


def test_evidence_id_is_deterministic():

    adapter = AnswerEvidenceAdapter()

    evaluation = create_evaluation()

    evidence1 = adapter.convert(
        evaluation
    )

    evidence2 = adapter.convert(
        evaluation
    )

    assert (
        evidence1.evidence_id
        == evidence2.evidence_id
    )