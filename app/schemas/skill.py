from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class SkillStatus(str, Enum):
    UNKNOWN = "unknown"
    UNVERIFIED = "unverified"
    DEVELOPING = "developing"
    PROFICIENT = "proficient"
    STRONG = "strong"


class SkillState(BaseModel):
    skill_id: str
    skill_name: str

    mastery: float = Field(
        ge=0.0,
        le=1.0
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0
    )

    status: SkillStatus

    evidence_count: int = Field(
        default=0,
        ge=0
    )

    last_evaluated: datetime | None = None

    previous_mastery: float | None = None

    mastery_change: float = 0.0

    evidence_types: list[str] = []