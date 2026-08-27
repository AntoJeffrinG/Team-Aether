from app.schemas.diagnostic import (
    DiagnosticQuestion,
    QuestionType,
)

from app.schemas.answer import (
    EvaluationLevel,
)

from app.services.answer_evaluation_service import (
    AnswerEvaluationService,
)


def create_question():

    return DiagnosticQuestion(
        question_id="python_002",
        skill_id="python",
        question=(
            "Write a Python function that returns "
            "the frequency of each element in a list."
        ),
        question_type=QuestionType.CODING,
        difficulty=0.45,
        expected_information_gain=0.75,
        estimated_time_minutes=5,
        prerequisite_skills=["python"],
    )


def test_empty_answer():

    service = AnswerEvaluationService()

    result = service.evaluate(
        question=create_question(),
        learner_id="user_001",
        answer="",
    )

    assert (
        result.evaluation_level
        == EvaluationLevel.INCORRECT
    )

    assert result.evidence_score == 0.0


def test_short_answer_is_partial():

    service = AnswerEvaluationService()

    result = service.evaluate(
        question=create_question(),
        learner_id="user_001",
        answer="Use a dictionary.",
    )

    assert (
        result.evaluation_level
        == EvaluationLevel.INCORRECT
    )

    assert "dictionary" in (
        result.concepts_demonstrated
    )


def test_good_answer_detects_concepts():

    service = AnswerEvaluationService()

    answer = (
        "I would create a function using def and "
        "return a dictionary. I would iterate through "
        "the list with a for loop and use each element "
        "as a key while incrementing its value."
    )

    result = service.evaluate(
        question=create_question(),
        learner_id="user_001",
        answer=answer,
    )

    assert result.correctness > 0.70

    assert "dictionary" in (
        result.concepts_demonstrated
    )

    assert "iteration" in (
        result.concepts_demonstrated
    )

    assert "function" in (
        result.concepts_demonstrated
    )


def test_strong_answer_has_high_evidence():

    service = AnswerEvaluationService()

    answer = (
        "I would define a function that creates an "
        "empty dictionary. Then I would iterate over "
        "the list using a for loop. For every element, "
        "I would check whether it exists as a key in "
        "the dictionary and increment its value. "
        "Finally, I would return the dictionary."
    )

    result = service.evaluate(
        question=create_question(),
        learner_id="user_001",
        answer=answer,
    )

    assert result.evidence_score > 0.70

    assert result.confidence > 0.70

    assert len(
        result.concepts_demonstrated
    ) >= 2


def test_explanation_is_generated():

    service = AnswerEvaluationService()

    result = service.evaluate(
        question=create_question(),
        learner_id="user_001",
        answer=(
            "I would use a dictionary and iterate "
            "through the list."
        ),
    )

    assert isinstance(
        result.explanation,
        str,
    )

    assert len(
        result.explanation
    ) > 20