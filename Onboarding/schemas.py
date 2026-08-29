from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, Field


class GoalProfile(BaseModel):
    title: Optional[str] = None
    domain: Optional[str] = None
    target_level: Optional[Literal["beginner", "intermediate", "advanced"]] = None


class ExperienceProfile(BaseModel):
    current_role: Optional[str] = None
    years: Optional[float] = None
    level: Optional[Literal["beginner", "intermediate", "advanced"]] = None


class SkillEntry(BaseModel):
    level: float = Field(..., ge=0.0, le=1.0)
    source: Literal["self_reported", "inferred"] = "self_reported"


class PreferencesProfile(BaseModel):
    learning_style: Optional[str] = None
    preferred_content: list[str] = Field(default_factory=list)


class ConstraintsProfile(BaseModel):
    weekly_hours: Optional[float] = None
    deadline: Optional[str] = None


class LearnerProfile(BaseModel):
    goal: Optional[GoalProfile] = None
    experience: Optional[ExperienceProfile] = None
    skills: dict[str, SkillEntry] = Field(default_factory=dict)
    preferences: Optional[PreferencesProfile] = None
    constraints: Optional[ConstraintsProfile] = None


# ── LLM structured output ────────────────────────────────────────────────────

class SkillItem(BaseModel):
    name: str
    level: float = Field(..., ge=0.0, le=1.0)
    source: Literal["self_reported", "inferred"] = "self_reported"


class OnboardingExtraction(BaseModel):
    assistant_message: str
    goal: Optional[GoalProfile] = None
    experience: Optional[ExperienceProfile] = None
    skills: list[SkillItem] = Field(default_factory=list)
    preferences: Optional[PreferencesProfile] = None
    constraints: Optional[ConstraintsProfile] = None
    missing_information: list[str] = Field(default_factory=list)
    completion_percentage: int = Field(..., ge=0, le=100)
    onboarding_complete: bool


# ── API shapes ────────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    session_id: str
    message: str
    profile: LearnerProfile
    completion_percentage: int
    onboarding_complete: bool
