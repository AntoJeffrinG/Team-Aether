from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class EvidenceType(str, Enum):
    SELF_REPORT = "self_report"
    DIAGNOSTIC = "diagnostic"
    ASSESSMENT = "assessment"
    PRACTICE = "practice"
    PROJECT = "project"
    COURSE_COMPLETION = "course_completion"
    CERTIFICATION = "certification"
    BEHAVIOR = "behavior"
    FEEDBACK = "feedback"


class Evidence(BaseModel):
    evidence_id: str

    learner_id: str

    skill_id: str

    evidence_type: EvidenceType

    score: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0
    )

    reliability: float = Field(
        ge=0.0,
        le=1.0
    )

    source_reference: str | None = None

    timestamp: datetime

    metadata: dict = {}


class EvidenceContribution(BaseModel):
    evidence_id: str

    skill_id: str

    raw_score: float

    reliability: float

    contribution: float

    evidence_type: EvidenceType


class EvidenceSummary(BaseModel):
    skill_id: str

    evidence_count: int

    weighted_score: float

    confidence: float

    strongest_evidence_type: EvidenceType | None = None