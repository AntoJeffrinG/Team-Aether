from enum import Enum

from pydantic import BaseModel, Field


class UncertaintyLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class SkillUncertainty(BaseModel):
    skill_id: str

    uncertainty: float = Field(
        ge=0.0,
        le=1.0
    )

    level: UncertaintyLevel

    evidence_count: int

    confidence: float

    verification_gap: float

    diagnostic_needed: bool