"""
Tests for the Aether deterministic intent detector.

These tests cover:
    - Normal intent classification
    - Intent boundaries
    - Ambiguous/unknown input
    - Regression cases for overlapping intents
"""

from backend.app.conversation.intent import detect_intent


# =====================================================================
# BASIC INTENT TESTS
# =====================================================================

def test_goal_definition():
    result = detect_intent(
        "I want to become an AI engineer."
    )

    assert result.intent == "goal_definition"
    assert result.confidence > 0


def test_skill_update():
    result = detect_intent(
        "I already know Python."
    )

    assert result.intent == "skill_update"
    assert result.confidence > 0


def test_recommendation_explanation():
    result = detect_intent(
        "Why did you recommend statistics?"
    )

    assert result.intent == "recommendation_explanation"
    assert result.confidence > 0


def test_challenge_recommendation():
    result = detect_intent(
        "I already know statistics. I don't need this."
    )

    assert result.intent == "challenge_recommendation"
    assert result.confidence > 0


def test_schedule_change():
    result = detect_intent(
        "I can only study 30 minutes a day."
    )

    assert result.intent == "schedule_change"
    assert result.confidence > 0


def test_assessment_request():
    result = detect_intent(
        "Quiz me on machine learning."
    )

    assert result.intent == "assessment_request"
    assert result.confidence > 0


def test_progress_query():
    result = detect_intent(
        "How am I doing with my progress?"
    )

    assert result.intent == "progress_query"
    assert result.confidence > 0


def test_preference_update():
    result = detect_intent(
        "I prefer hands-on projects."
    )

    assert result.intent == "preference_update"
    assert result.confidence > 0


def test_feedback():
    result = detect_intent(
        "This course is too long."
    )

    assert result.intent == "feedback"
    assert result.confidence > 0


def test_concept_question():
    result = detect_intent(
        "What is gradient descent?"
    )

    assert result.intent == "concept_question"
    assert result.confidence > 0


def test_unknown_message():
    result = detect_intent(
        "The weather is nice today."
    )

    assert result.intent == "unknown"
    assert result.confidence < 0.5


# =====================================================================
# OVERLAPPING-INTENT REGRESSION TESTS
# =====================================================================

def test_simple_skill_claim_is_not_a_challenge():
    """
    Merely saying that the learner knows a skill should update
    the learner context, not challenge a recommendation.
    """

    result = detect_intent(
        "I already know Python."
    )

    assert result.intent == "skill_update"
    assert result.intent != "challenge_recommendation"


def test_explicit_course_challenge():
    """
    A learner explicitly rejecting a course/resource should be
    classified as a recommendation challenge.
    """

    result = detect_intent(
        "I already know Python, so I don't need this course."
    )

    assert result.intent == "challenge_recommendation"


def test_question_about_recommendation_is_not_challenge():
    """
    Asking WHY a recommendation was made is different from rejecting it.
    """

    result = detect_intent(
        "Why did you recommend statistics?"
    )

    assert result.intent == "recommendation_explanation"


def test_general_why_question():
    """
    A normal educational question beginning with 'Why' should be
    classified as a concept question.
    """

    result = detect_intent(
        "Why is gradient descent useful?"
    )

    assert result.intent == "concept_question"


def test_why_does_question():
    result = detect_intent(
        "Why does overfitting happen?"
    )

    assert result.intent == "concept_question"


# =====================================================================
# EDGE CASE TESTS
# =====================================================================

def test_empty_message():
    result = detect_intent("")

    assert result.intent == "unknown"
    assert result.confidence == 0.0


def test_whitespace_only_message():
    result = detect_intent("     ")

    assert result.intent == "unknown"
    assert result.confidence == 0.0


def test_case_insensitivity():
    result = detect_intent(
        "I WANT TO BECOME AN AI ENGINEER."
    )

    assert result.intent == "goal_definition"


def test_extra_whitespace():
    result = detect_intent(
        "   I    already     know    Python.   "
    )

    assert result.intent == "skill_update"


def test_explicit_skip_request():
    result = detect_intent(
        "Please skip this course."
    )

    assert result.intent == "challenge_recommendation"


def test_learning_time_in_hours():
    result = detect_intent(
        "I can study 2 hours a day."
    )

    assert result.intent == "schedule_change"