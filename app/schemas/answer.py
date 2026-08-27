from enum import Enum

from pydantic import BaseModel, Field


class EvaluationLevel(str, Enum):
    INCORRECT = "incorrect"
    PARTIAL = "partial"
    CORRECT = "correct"
    STRONG = "strong"


class AnswerEvaluation(BaseModel):
    question_id: str
    learner_id: str
    skill_id: str

    correctness: float = Field(
        ge=0.0,
        le=1.0
    )

    reasoning_quality: float = Field(
        ge=0.0,
        le=1.0
    )

    concepts_demonstrated: list[str] = []

    misconceptions: list[str] = []

    evaluation_level: EvaluationLevel

    confidence: float = Field(
        ge=0.0,
        le=1.0
    )

    evidence_score: float = Field(
        ge=0.0,
        le=1.0
    )

    explanation: str