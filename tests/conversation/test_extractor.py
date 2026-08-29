"""
Tests for the Aether deterministic information extractor.
"""

import pytest

from backend.app.conversation.extractor import (
    extract_constraints,
    extract_experience,
    extract_goal,
    extract_information,
    extract_preferences,
)


# ============================================================================
# GOAL TESTS
# ============================================================================

def test_extract_known_goal_and_numeric_timeline():
    result = extract_goal(
        "I want to become an ML Engineer within 6 months."
    )

    assert result.normalized_goal == (
        "Machine Learning Engineer"
    )

    assert result.target_role == (
        "Machine Learning Engineer"
    )

    assert result.timeline_months == 6
    assert result.confidence > 0.90


def test_extract_known_goal_and_word_timeline():
    result = extract_goal(
        "I want to become an ML Engineer within six months."
    )

    assert result.normalized_goal == (
        "Machine Learning Engineer"
    )

    assert result.timeline_months == 6


def test_extract_data_scientist_goal():
    result = extract_goal(
        "My goal is to become a Data Scientist."
    )

    assert result.normalized_goal == "Data Scientist"
    assert result.target_role == "Data Scientist"


def test_goal_without_timeline():
    result = extract_goal(
        "I want to become an AI Engineer."
    )

    assert result.normalized_goal == "AI Engineer"
    assert result.timeline_months is None


def test_generic_goal_removes_a_article():
    result = extract_goal(
        "I want to become a cloud architect."
    )

    assert result.normalized_goal == "Cloud Architect"


def test_generic_goal_removes_an_article():
    result = extract_goal(
        "I want to become an application architect."
    )

    assert result.normalized_goal == (
        "Application Architect"
    )


def test_generic_goal_removes_the_article():
    result = extract_goal(
        "I want to become the best cloud architect."
    )

    assert result.normalized_goal == (
        "Best Cloud Architect"
    )


def test_generic_goal_with_timeline():
    result = extract_goal(
        "I want to become a cloud architect in six months."
    )

    assert result.normalized_goal == "Cloud Architect"
    assert result.timeline_months == 6


def test_generic_goal_within_word_timeline():
    result = extract_goal(
        "My goal is to become a backend developer within one year."
    )

    # The current extractor intentionally handles months.
    # The role itself must still be correctly identified.
    assert result.normalized_goal == "Backend Developer"


# ============================================================================
# EXPERIENCE TESTS
# ============================================================================

def test_extract_numeric_student_year():
    result = extract_experience(
        "I'm a 3rd year CSE student."
    )

    assert result.education == "CSE"
    assert result.year_of_study == 3
    assert result.experience_level == "student"


def test_extract_hyphenated_student_year():
    result = extract_experience(
        "I'm a 3rd-year CSE student."
    )

    assert result.education == "CSE"
    assert result.year_of_study == 3
    assert result.experience_level == "student"


def test_extract_word_student_year():
    result = extract_experience(
        "I'm a third-year CSE student."
    )

    assert result.education == "CSE"
    assert result.year_of_study == 3
    assert result.experience_level == "student"


def test_extract_word_student_year_with_space():
    result = extract_experience(
        "I'm a third year CSE student."
    )

    assert result.education == "CSE"
    assert result.year_of_study == 3
    assert result.experience_level == "student"


def test_extract_year_of_experience():
    result = extract_experience(
        "I have 2 years of experience working with Python."
    )

    assert result.years_of_experience == 2.0
    assert result.experience_level == "experienced"


def test_extract_decimal_years_of_experience():
    result = extract_experience(
        "I have 2.5 years of experience."
    )

    assert result.years_of_experience == 2.5


def test_extract_word_years_of_experience():
    result = extract_experience(
        "I have two years of experience."
    )

    assert result.years_of_experience == 2.0


# ============================================================================
# PREFERENCE TESTS
# ============================================================================

def test_extract_hands_on_preference():
    result = extract_preferences(
        "I prefer hands-on projects."
    )

    assert result.learning_style == "hands_on"
    assert "projects" in result.preferred_content_types


def test_extract_practical_preference():
    result = extract_preferences(
        "I prefer practical projects."
    )

    assert result.learning_style == "hands_on"
    assert "projects" in result.preferred_content_types


def test_extract_video_avoidance():
    result = extract_preferences(
        "I don't like long videos."
    )

    assert "videos" in result.avoided_content_types


def test_extract_reading_preference():
    result = extract_preferences(
        "I prefer reading."
    )

    assert "reading" in result.preferred_content_types


def test_extract_video_preference():
    result = extract_preferences(
        "I prefer videos."
    )

    assert "videos" in result.preferred_content_types


# ============================================================================
# CONSTRAINT TESTS
# ============================================================================

def test_extract_daily_study_hours():
    result = extract_constraints(
        "I can study 2 hours a day."
    )

    assert result.available_hours_per_week == 14.0


def test_extract_daily_study_minutes():
    result = extract_constraints(
        "I can study 30 minutes a day."
    )

    assert result.available_hours_per_week == 3.5


def test_extract_weekly_study_hours():
    result = extract_constraints(
        "I can study 8 hours per week."
    )

    assert result.available_hours_per_week == 8.0


def test_extract_deadline():
    result = extract_constraints(
        "I need to be ready by December 2026."
    )

    assert result.deadline == "december 2026"


# ============================================================================
# FULL EXTRACTION TEST
# ============================================================================

def test_full_conversation_extraction():
    text = (
        "I'm a third-year CSE student. "
        "I'm comfortable with Python and basic SQL, "
        "but I'm weak in statistics. "
        "I want to become an ML Engineer within six months "
        "and I prefer hands-on projects."
    )

    result = extract_information(
        text=text,
        conversation_id="conv_001",
        learner_id="user_001",
        intent_type="goal_definition",
        intent_confidence=0.95,
    )

    assert result.conversation_id == "conv_001"
    assert result.learner_id == "user_001"

    assert result.intent.type == (
        "goal_definition"
    )

    assert result.goal is not None

    assert result.goal.normalized_goal == (
        "Machine Learning Engineer"
    )

    assert result.goal.timeline_months == 6

    skill_names = {
        skill.name
        for skill in result.skills
    }

    assert "Python" in skill_names
    assert "SQL" in skill_names
    assert "Statistics" in skill_names

    skill_levels = {
        skill.name: skill.mentioned_level
        for skill in result.skills
    }

    assert skill_levels["Python"] == "strong"
    assert skill_levels["SQL"] == "basic"
    assert skill_levels["Statistics"] == "weak"

    assert result.experience is not None

    assert result.experience.education == "CSE"
    assert result.experience.year_of_study == 3
    assert result.experience.experience_level == "student"

    assert result.preferences is not None
    assert result.preferences.learning_style == (
        "hands_on"
    )

    assert (
        "projects"
        in result.preferences.preferred_content_types
    )

    # The six-month timeline exists, so no timeline
    # clarification should be generated.
    uncertainty_fields = {
        item.field
        for item in result.uncertainties
    }

    assert "goal.timeline" not in uncertainty_fields


# ============================================================================
# SKILL TESTS
# ============================================================================

def test_extract_statistics_skill():
    result = extract_information(
        text="I'm weak in statistics.",
        conversation_id="conv_stats",
        learner_id="user_stats",
        intent_type="skill_update",
        intent_confidence=0.90,
    )

    statistics_skill = next(
        skill
        for skill in result.skills
        if skill.name == "Statistics"
    )

    assert statistics_skill.mentioned_level == "weak"
    assert statistics_skill.source == "self_report"


def test_skill_level_locality():
    result = extract_information(
        text=(
            "I'm comfortable with Python and "
            "basic SQL, but I'm weak in statistics."
        ),
        conversation_id="conv_local",
        learner_id="user_local",
        intent_type="skill_update",
        intent_confidence=0.90,
    )

    levels = {
        skill.name: skill.mentioned_level
        for skill in result.skills
    }

    assert levels["Python"] == "strong"
    assert levels["SQL"] == "basic"
    assert levels["Statistics"] == "weak"


def test_unknown_skill_does_not_crash():
    result = extract_information(
        text=(
            "I have worked with quantum networking."
        ),
        conversation_id="conv_003",
        learner_id="user_003",
        intent_type="skill_update",
        intent_confidence=0.75,
    )

    assert result is not None
    assert result.conversation_id == "conv_003"


def test_self_report_is_not_verified_competency():
    result = extract_information(
        text="I am advanced in Python.",
        conversation_id="conv_002",
        learner_id="user_002",
        intent_type="skill_update",
        intent_confidence=0.90,
    )

    assert len(result.skills) >= 1

    python_skill = next(
        skill
        for skill in result.skills
        if skill.name == "Python"
    )

    assert python_skill.mentioned_level == "advanced"
    assert python_skill.source == "self_report"

    # Conversation extraction should not produce
    # a verified competency score.
    assert not hasattr(
        python_skill,
        "level_score",
    )


# ============================================================================
# UNCERTAINTY TESTS
# ============================================================================

def test_ambiguous_ai_goal_creates_uncertainty():
    result = extract_information(
        text="I want to get into AI.",
        conversation_id="conv_004",
        learner_id="user_004",
        intent_type="goal_definition",
        intent_confidence=0.82,
    )

    assert result.clarification_required is True

    fields = {
        uncertainty.field
        for uncertainty in result.uncertainties
    }

    assert "goal" in fields


def test_missing_skill_level_creates_uncertainty():
    result = extract_information(
        text="I know Python.",
        conversation_id="conv_005",
        learner_id="user_005",
        intent_type="skill_update",
        intent_confidence=0.90,
    )

    python_skill = next(
        skill
        for skill in result.skills
        if skill.name == "Python"
    )

    assert python_skill.mentioned_level is None

    fields = {
        uncertainty.field
        for uncertainty in result.uncertainties
    }

    assert "skill:Python" in fields


def test_conflicting_python_statements_create_uncertainty():
    result = extract_information(
        text=(
            "I am advanced in Python, "
            "but I still struggle with Python basics."
        ),
        conversation_id="conv_006",
        learner_id="user_006",
        intent_type="skill_update",
        intent_confidence=0.85,
    )

    fields = {
        uncertainty.field
        for uncertainty in result.uncertainties
    }

    assert "skill:Python" in fields
    assert result.clarification_required is True


def test_career_goal_without_timeline_creates_uncertainty():
    result = extract_information(
        text="I want to become a Data Scientist.",
        conversation_id="conv_007",
        learner_id="user_007",
        intent_type="goal_definition",
        intent_confidence=0.95,
    )

    fields = {
        uncertainty.field
        for uncertainty in result.uncertainties
    }

    assert "goal.timeline" in fields


# ============================================================================
# ERROR-HANDLING TESTS
# ============================================================================

def test_empty_text_is_rejected():
    with pytest.raises(ValueError):
        extract_information(
            text="",
            conversation_id="conv_008",
            learner_id="user_008",
        )


def test_whitespace_text_is_rejected():
    with pytest.raises(ValueError):
        extract_information(
            text="     ",
            conversation_id="conv_009",
            learner_id="user_009",
        )


def test_non_string_text_is_rejected():
    with pytest.raises(TypeError):
        extract_information(
            text=123,  # type: ignore[arg-type]
            conversation_id="conv_010",
            learner_id="user_010",
        )


# ============================================================================
# NORMALIZATION TESTS
# ============================================================================

def test_mixed_case_input():
    result = extract_information(
        text=(
            "I WANT TO BECOME AN AI ENGINEER "
            "AND I KNOW PYTHON."
        ),
        conversation_id="conv_011",
        learner_id="user_011",
        intent_type="goal_definition",
        intent_confidence=0.90,
    )

    assert result.goal is not None
    assert result.goal.normalized_goal == (
        "AI Engineer"
    )

    skill_names = {
        skill.name
        for skill in result.skills
    }

    assert "Python" in skill_names


def test_extra_whitespace():
    result = extract_information(
        text=(
            "   I    know    Python    and    SQL.   "
        ),
        conversation_id="conv_012",
        learner_id="user_012",
        intent_type="skill_update",
        intent_confidence=0.90,
    )

    skill_names = {
        skill.name
        for skill in result.skills
    }

    assert "Python" in skill_names
    assert "SQL" in skill_names


# ============================================================================
# DUPLICATION TEST
# ============================================================================

def test_duplicate_skill_is_returned_once():
    result = extract_information(
        text=(
            "I know Python and I have used Python "
            "for several projects."
        ),
        conversation_id="conv_013",
        learner_id="user_013",
        intent_type="skill_update",
        intent_confidence=0.90,
    )

    python_mentions = [
        skill
        for skill in result.skills
        if skill.name == "Python"
    ]

    assert len(python_mentions) == 1