from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field



class Goal(BaseModel):
    title: Optional[str] = None
    domain: Optional[str] = None
    target_level: Optional[str] = None


class Experience(BaseModel):
    current_role: Optional[str] = None
    years: Optional[float] = None
    level: Optional[str] = None


class Preferences(BaseModel):
    learning_style: Optional[str] = None
    preferred_content: List[str] = Field(default_factory=list)


class Constraints(BaseModel):
    weekly_hours: Optional[float] = None
    deadline: Optional[str] = None


class OnboardingSkillInput(BaseModel):
    level: float = Field(..., ge=0.0, le=1.0)
    source: str = "self_reported"


class NormalizedSkill(BaseModel):
    name: str
    mastery: float = Field(..., ge=0.0, le=1.0)
    confidence: float = Field(default=0.75, ge=0.0, le=1.0)
    source: str = "self_reported"


class LearnerTwinState(BaseModel):
    profile_completeness: float = Field(..., ge=0.0, le=1.0)


# ── Input (From Onboarding) ─────────────────────────────────────────────────

class OnboardingProfileInput(BaseModel):
    user_id: str = Field(..., min_length=1)
    goal: Optional[Goal] = None
    experience: Optional[Experience] = None
    skills: Dict[str, OnboardingSkillInput] = Field(default_factory=dict)
    preferences: Optional[Preferences] = None
    constraints: Optional[Constraints] = None
    onboarding_status: Optional[str] = "completed"


# ── Output (Normalized Learner Twin) ──────────────────────────────────────────

class LearnerTwinResponse(BaseModel):
    learner_id: str
    goal: Optional[Goal] = None
    experience: Optional[Experience] = None
    skills: List[NormalizedSkill] = Field(default_factory=list)
    preferences: Optional[Preferences] = None
    constraints: Optional[Constraints] = None
    state: LearnerTwinState


# ── Patch Request ─────────────────────────────────────────────────────────────

class LearnerTwinPatchRequest(BaseModel):
    goal: Optional[Goal] = None
    experience: Optional[Experience] = None
    skills: Optional[List[NormalizedSkill]] = None
    preferences: Optional[Preferences] = None
    constraints: Optional[Constraints] = None
