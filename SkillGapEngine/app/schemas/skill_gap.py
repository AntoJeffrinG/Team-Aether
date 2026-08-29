from __future__ import annotations

from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field


# ── Input Schemas (Learner Twin output format) ───────────────────────────────

class GoalInput(BaseModel):
    title: Optional[str] = None
    domain: Optional[str] = None
    target_level: Optional[str] = None


class SkillInput(BaseModel):
    name: str
    mastery: float = Field(..., ge=0.0, le=1.0)
    confidence: Optional[float] = Field(default=0.75, ge=0.0, le=1.0)
    source: Optional[str] = "self_reported"


class SkillGapAnalysisRequest(BaseModel):
    learner_id: str = Field(..., min_length=1)
    goal: Union[GoalInput, str] = Field(..., description="Target role or Goal object")
    skills: List[SkillInput] = Field(default_factory=list)
    experience: Optional[Dict[str, Any]] = None
    preferences: Optional[Dict[str, Any]] = None
    constraints: Optional[Dict[str, Any]] = None


# ── Output Schemas ────────────────────────────────────────────────────────────

class MasteredSkill(BaseModel):
    skill: str
    mastery: float
    required: float


class SkillGap(BaseModel):
    skill: str
    current_mastery: float
    required_mastery: float
    gap: float
    importance: float
    priority: float


class SkillGapAnalysisResponse(BaseModel):
    learner_id: str
    goal: str
    mastered_skills: List[MasteredSkill] = Field(default_factory=list)
    skill_gaps: List[SkillGap] = Field(default_factory=list)
    overall_gap: float = Field(..., ge=0.0, le=1.0)
