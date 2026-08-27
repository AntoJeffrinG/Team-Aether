from datetime import datetime
from pydantic import BaseModel, Field


class Intent(BaseModel):
    type: str
    confidence: float = Field(ge=0.0, le=1.0)


class GoalContext(BaseModel):
    raw_text: str
    normalized_goal: str
    timeline_months: int | None = None
    confidence: float = Field(ge=0.0, le=1.0)


class SkillMention(BaseModel):
    name: str
    mentioned_level: str | None = None
    level_score: float | None = Field(default=None, ge=0.0, le=1.0)
    source: str
    confidence: float = Field(ge=0.0, le=1.0)


class ExperienceContext(BaseModel):
    education: str | None = None
    experience_level: str | None = None
    confidence: float = Field(ge=0.0, le=1.0)


class PreferenceContext(BaseModel):
    learning_style: str | None = None
    content_preference: list[str] = []
    confidence: float = Field(ge=0.0, le=1.0)


class ConstraintContext(BaseModel):
    available_hours_per_week: float | None = None
    deadline: datetime | None = None
    confidence: float = Field(ge=0.0, le=1.0)


class ConversationContext(BaseModel):
    conversation_id: str
    learner_id: str
    timestamp: datetime

    intent: Intent

    goal: GoalContext | None = None

    skills: list[SkillMention] = []

    experience: ExperienceContext | None = None

    preferences: PreferenceContext | None = None

    constraints: ConstraintContext | None = None

    user_feedback: list = []

    uncertainties: list[str] = []

    clarification_required: bool = False