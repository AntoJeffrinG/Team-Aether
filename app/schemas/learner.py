from datetime import datetime

from pydantic import BaseModel

from app.schemas.goal import GoalState
from app.schemas.skill import SkillState
from app.schemas.preference import PreferenceState


class LearnerProfile(BaseModel):
    education: str | None = None
    experience_level: str | None = None


class LearnerState(BaseModel):
    learner_id: str

    version: int

    updated_at: datetime

    profile: LearnerProfile

    goals: list[GoalState]

    skills: list[SkillState]

    preferences: list[PreferenceState]

    constraints: dict

    uncertainties: list[str]