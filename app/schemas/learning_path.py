from pydantic import BaseModel, Field


class LearningPathItem(BaseModel):
    """
    Represents one skill/topic recommended
    in the learner's personalized learning path.
    """

    skill_id: str

    skill_name: str

    priority: float = Field(
        ge=0.0,
        le=1.0,
    )

    reason: str

    estimated_time_minutes: int = Field(
        gt=0,
    )

    prerequisites: list[str] = []


class LearningPath(BaseModel):
    """
    Represents a personalized learning path
    generated from the learner's intelligence state.
    """

    learner_id: str

    items: list[LearningPathItem]

    total_estimated_time_minutes: int = Field(
        ge=0,
    )

    explanation: str