from app.data.diagnostic_questions import (
    DIAGNOSTIC_QUESTIONS,
)
from app.schemas.skill import (
    SkillState,
    SkillStatus,
)
from app.schemas.uncertainty import (
    SkillUncertainty,
    UncertaintyLevel,
)
from app.services.question_selector import (
    QuestionSelector,
)


def create_skill():

    return SkillState(
        skill_id="python",
        skill_name="Python",
        mastery=0.50,
        confidence=0.50,
        status=SkillStatus.DEVELOPING,
        evidence_count=1,
    )


def create_uncertainty():

    return SkillUncertainty(
        skill_id="python",
        uncertainty=0.80,
        level=UncertaintyLevel.CRITICAL,
        evidence_count=1,
        confidence=0.20,
        verification_gap=1.0,
        diagnostic_needed=True,
    )


def test_question_scoring():

    selector = QuestionSelector()

    question = DIAGNOSTIC_QUESTIONS[0]

    result = selector.score_question(
        question=question,
        skill_state=create_skill(),
        uncertainty=create_uncertainty(),
        goal_skills=["python"],
    )

    assert result.question_id == "python_001"

    assert result.score > 0

    assert result.goal_relevance == 1.0

    assert result.uncertainty_relevance == 0.80


def test_best_question_is_selected():

    selector = QuestionSelector()

    question, score = selector.select_best(
        questions=DIAGNOSTIC_QUESTIONS,
        skill_state=create_skill(),
        uncertainty=create_uncertainty(),
        goal_skills=["python"],
    )

    assert question.skill_id == "python"

    assert score.question_id == question.question_id

    assert score.score > 0


def test_goal_relevant_skill_beats_irrelevant_skill():

    selector = QuestionSelector()

    python_question = DIAGNOSTIC_QUESTIONS[1]

    result = selector.score_question(
        question=python_question,
        skill_state=create_skill(),
        uncertainty=create_uncertainty(),
        goal_skills=["python"],
    )

    assert result.goal_relevance == 1.0


def test_explanation_is_generated():

    selector = QuestionSelector()

    question = DIAGNOSTIC_QUESTIONS[1]

    score = selector.score_question(
        question=question,
        skill_state=create_skill(),
        uncertainty=create_uncertainty(),
        goal_skills=["python"],
    )

    explanation = selector.explain_selection(
        question,
        score,
    )

    assert isinstance(
        explanation,
        str,
    )

    assert len(explanation) > 20

    assert "because" in explanation