from enum import Enum

from pydantic import BaseModel, Field


class QuestionType(str, Enum):
    """
    Type of diagnostic question.
    """

    CONCEPTUAL = "conceptual"
    CODING = "coding"
    SCENARIO = "scenario"


class DiagnosticQuestion(BaseModel):
    """
    Represents a diagnostic question selected
    to estimate a learner's skill level.
    """

    question_id: str

    skill_id: str

    question: str

    question_type: QuestionType

    difficulty: float = Field(
        ge=0.0,
        le=1.0,
    )

    expected_information_gain: float = Field(
        ge=0.0,
        le=1.0,
    )

    estimated_time_minutes: int = Field(
        gt=0,
    )

    prerequisite_skills: list[str] = Field(
        default_factory=list,
    )


class QuestionScore(BaseModel):
    """
    Represents the intelligence score assigned
    to a diagnostic question.
    """

    question_id: str

    score: float = Field(
        ge=0.0,
    )

    goal_relevance: float = Field(
        ge=0.0,
        le=1.0,
    )

    uncertainty_relevance: float = Field(
        ge=0.0,
        le=1.0,
    )

    information_gain: float = Field(
        ge=0.0,
        le=1.0,
    )

    difficulty_fit: float = Field(
        ge=0.0,
        le=1.0,
    )

    prerequisite_value: float = Field(
        ge=0.0,
        le=1.0,
    )

    burden_penalty: float = Field(
        ge=0.0,
        le=1.0,
    )