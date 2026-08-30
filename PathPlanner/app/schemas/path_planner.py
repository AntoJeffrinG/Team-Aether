from __future__ import annotations

from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field


# ── Input Models (from Skill Gap Engine) ──────────────────────────────────────

class MasteredSkillInput(BaseModel):
    skill: str
    mastery: float
    required: float


class SkillGapInput(BaseModel):
    skill: str
    current_mastery: float
    required_mastery: float
    gap: float
    importance: float
    priority: float


class GoalInputObject(BaseModel):
    title: Optional[str] = None
    domain: Optional[str] = None
    target_level: Optional[str] = None


class PathPlannerRequest(BaseModel):
    learner_id: str = Field(..., min_length=1)
    goal: Union[GoalInputObject, str] = Field(..., description="Target role or Goal object")
    mastered_skills: List[MasteredSkillInput] = Field(default_factory=list)
    skill_gaps: List[SkillGapInput] = Field(default_factory=list)
    weekly_hours: Optional[float] = Field(default=None, ge=1.0, le=168.0)
    overall_gap: Optional[float] = None


# ── Output Models ─────────────────────────────────────────────────────────────

class LearningResource(BaseModel):
    title: str
    type: str
    url: str
    duration: Optional[str] = None


class Milestone(BaseModel):
    step: int
    skill: str
    reason: str
    current_mastery: float
    target_mastery: float
    gap: float
    priority: float
    prerequisites: List[str] = Field(default_factory=list)
    estimated_weeks: Optional[int] = None
    resources: List[LearningResource] = Field(default_factory=list)


class LearningPath(BaseModel):
    path_id: str
    milestones: List[Milestone] = Field(default_factory=list)


class PathPlannerResponse(BaseModel):
    learner_id: str
    goal: str
    path: LearningPath
    total_estimated_weeks: Optional[int] = None


# ── Goal Skills Inspection Schema ─────────────────────────────────────────────

class SkillPrerequisiteInfo(BaseModel):
    skill: str
    prerequisites: List[str] = Field(default_factory=list)


class GoalSkillsResponse(BaseModel):
    goal: str
    skills: List[SkillPrerequisiteInfo] = Field(default_factory=list)
