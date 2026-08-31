"""
Aether Unified Backend & Orchestrator Server.
Connects the 4 Aether core components:
  1. Onboarding (Conversation & Profile Extraction)
  2. Learner Twin (Normalized State & Skill Upsert)
  3. Skill Gap Engine (Deterministic Mastery Gap & Priority)
  4. Path Planner (Prerequisite-aware Learning Milestones)

Provides:
  - POST /api/v1/onboarding/chat
  - POST /api/v1/learner-twin
  - GET  /api/v1/learner-twin/{learner_id}
  - POST /api/v1/skill-gap/analyze
  - POST /api/v1/path-planner/generate
  - POST /api/v1/journey/generate (End-to-End Orchestration)
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIST_DIR = BASE_DIR / "frontend" / "dist"

load_dotenv(BASE_DIR / "Onboarding" / ".env")

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(name)s — %(message)s")
logger = logging.getLogger("aether-orchestrator")

app = FastAPI(
    title="Aether Platform API",
    description="Unified API & Journey Orchestrator for Aether Adaptive Learning Platform",
    version="1.0.0",
)

# Enable CORS for React Vite frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include additional routers
from recommend_courses.routes import router as recommend_router
app.include_router(recommend_router)


# ── Clean Component Module Loading ────────────────────────────────────────────

# 1. Onboarding
from Onboarding import schemas as onboarding_schemas
from Onboarding import service as onboarding_service

# 2. Learner Twin
from LearnerTwin.app.database import Base as LT_Base, SessionLocal as LT_SessionLocal, engine as LT_engine
from LearnerTwin.app.schemas.learner_twin import (
    Constraints as LT_Constraints,
    Experience as LT_Experience,
    Goal as LT_Goal,
    LearnerTwinPatchRequest,
    LearnerTwinResponse,
    NormalizedSkill,
    OnboardingProfileInput,
    OnboardingSkillInput,
    Preferences as LT_Preferences,
)
from LearnerTwin.app.services.learner_twin_service import LearnerTwinService

LT_Base.metadata.create_all(bind=LT_engine)

# 3. Skill Gap Engine
from SkillGapEngine.app.schemas.skill_gap import (
    MasteredSkill as SGMasteredSkill,
    SkillGap as SGSkillGap,
    SkillGapAnalysisRequest,
    SkillGapAnalysisResponse,
    SkillInput as SGSkillInput,
)
from SkillGapEngine.app.services.skill_gap_service import SkillGapService

# 4. Path Planner
from PathPlanner.app.schemas.path_planner import (
    GoalSkillsResponse,
    LearningPath,
    MasteredSkillInput as PPMasteredSkillInput,
    Milestone,
    PathPlannerRequest,
    PathPlannerResponse,
    SkillGapInput as PPSkillGapInput,
)
from PathPlanner.app.services.path_planner_service import PathPlannerService


# ── Orchestrated Journey Models ───────────────────────────────────────────────

class JourneyGenerateRequest(BaseModel):
    user_id: str = Field(default="AETHER-USER", min_length=1)
    onboarding_profile: Dict[str, Any] = Field(..., description="Output profile from Onboarding chat")


class PersonalizationSummary(BaseModel):
    experience: str
    target_role: str
    learning_style: str
    weekly_hours: float


class JourneyResponse(BaseModel):
    learner_id: str
    goal: str
    learner_twin: LearnerTwinResponse
    skill_gap: SkillGapAnalysisResponse
    path_planner: PathPlannerResponse
    readiness_percentage: int
    explanation: str
    personalization_summary: PersonalizationSummary


# ── Helper to build deterministic explanation ─────────────────────────────────

def _generate_explanation(
    goal: str,
    mastered: List[SGMasteredSkill],
    milestones: List[Milestone],
) -> str:
    mastered_names = [m.skill for m in mastered]
    first_milestone = milestones[0].skill if milestones else "the core fundamentals"

    explanation_parts = []
    if first_milestone:
        explanation_parts.append(
            f"Aether placed {first_milestone} first because it is a foundational prerequisite for your target {goal} curriculum."
        )

    if mastered_names:
        skills_str = ", ".join(mastered_names[:3])
        explanation_parts.append(
            f"Your existing proficiency in {skills_str} allows you to bypass the basics and accelerate directly into higher-leverage milestones."
        )
    else:
        explanation_parts.append(
            "Your learning route is sequenced so each milestone builds progressively upon the previous one with zero dead ends."
        )

    return " ".join(explanation_parts)


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "service": "aether-unified-platform"}


# 1. Onboarding Chat Endpoint
@app.post("/api/v1/onboarding/chat", response_model=onboarding_schemas.ChatResponse)
async def onboarding_chat_endpoint(body: onboarding_schemas.ChatRequest):
    if not body.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    try:
        return await onboarding_service.handle_message(session_id=body.session_id, user_message=body.message.strip())
    except Exception as exc:
        logger.error("Onboarding chat error: %s", exc, exc_info=True)
        raise HTTPException(status_code=503, detail="Aether is temporarily unavailable.")


# 2. Learner Twin Endpoints
@app.post("/api/v1/learner-twin", response_model=LearnerTwinResponse, status_code=status.HTTP_201_CREATED)
def create_learner_twin_endpoint(payload: OnboardingProfileInput):
    db = LT_SessionLocal()
    try:
        return LearnerTwinService.create_or_replace_twin(db=db, onboarding_data=payload)
    finally:
        db.close()


@app.get("/api/v1/learner-twin/{learner_id}", response_model=LearnerTwinResponse)
def get_learner_twin_endpoint(learner_id: str):
    db = LT_SessionLocal()
    try:
        twin = LearnerTwinService.get_twin(db=db, learner_id=learner_id)
        if not twin:
            raise HTTPException(status_code=404, detail="Learner Twin not found.")
        return twin
    finally:
        db.close()


@app.patch("/api/v1/learner-twin/{learner_id}", response_model=LearnerTwinResponse)
def patch_learner_twin_endpoint(learner_id: str, patch_data: LearnerTwinPatchRequest):
    db = LT_SessionLocal()
    try:
        updated_twin = LearnerTwinService.patch_twin(db=db, learner_id=learner_id, patch_data=patch_data)
        if not updated_twin:
            raise HTTPException(status_code=404, detail="Learner Twin not found.")
        return updated_twin
    finally:
        db.close()


# 3. Skill Gap Endpoint
@app.post("/api/v1/skill-gap/analyze", response_model=SkillGapAnalysisResponse)
def skill_gap_analyze_endpoint(request: SkillGapAnalysisRequest):
    return SkillGapService.analyze_skill_gap(request=request)


# 4. Path Planner Endpoints
@app.post("/api/v1/path-planner/generate", response_model=PathPlannerResponse)
def path_planner_generate_endpoint(request: PathPlannerRequest):
    return PathPlannerService.generate_path(request=request)


@app.get("/api/v1/path-planner/skills/{goal}", response_model=GoalSkillsResponse)
def path_planner_skills_endpoint(goal: str):
    return PathPlannerService.get_goal_skills(goal_name=goal)


# 5. End-to-End Journey Orchestrator Endpoint
@app.post("/api/v1/journey/generate", response_model=JourneyResponse)
def generate_complete_journey(req: JourneyGenerateRequest):
    """
    Orchestrates: Onboarding Profile -> Learner Twin -> Skill Gap -> Path Planner -> Complete Journey
    """
    raw_profile = req.onboarding_profile
    user_id = req.user_id

    # Format skills dictionary for Learner Twin
    raw_skills = raw_profile.get("skills", {})
    twin_skills: Dict[str, OnboardingSkillInput] = {}

    if isinstance(raw_skills, dict):
        for name, data in raw_skills.items():
            if isinstance(data, dict):
                twin_skills[name] = OnboardingSkillInput(
                    level=float(data.get("level", 0.5)),
                    source=str(data.get("source", "self_reported")),
                )
            elif isinstance(data, (int, float)):
                twin_skills[name] = OnboardingSkillInput(level=float(data), source="self_reported")
    elif isinstance(raw_skills, list):
        for item in raw_skills:
            if isinstance(item, dict) and "name" in item:
                twin_skills[item["name"]] = OnboardingSkillInput(
                    level=float(item.get("level", 0.5)),
                    source=str(item.get("source", "self_reported")),
                )

    # Parse Goal
    raw_goal = raw_profile.get("goal")
    goal_obj = None
    if isinstance(raw_goal, str):
        goal_obj = LT_Goal(title=raw_goal)
    elif isinstance(raw_goal, dict):
        goal_obj = LT_Goal(**raw_goal)

    # Parse Experience
    raw_exp = raw_profile.get("experience")
    exp_obj = None
    if isinstance(raw_exp, dict):
        exp_obj = LT_Experience(**raw_exp)

    # Parse Preferences
    raw_pref = raw_profile.get("preferences")
    pref_obj = None
    if isinstance(raw_pref, dict):
        pref_obj = LT_Preferences(**raw_pref)

    # Parse Constraints
    raw_cons = raw_profile.get("constraints")
    cons_obj = None
    if isinstance(raw_cons, dict):
        cons_obj = LT_Constraints(**raw_cons)

    twin_input = OnboardingProfileInput(
        user_id=user_id,
        goal=goal_obj,
        experience=exp_obj,
        skills=twin_skills,
        preferences=pref_obj,
        constraints=cons_obj,
        onboarding_status="completed",
    )

    # 1. Learner Twin
    db = LT_SessionLocal()
    try:
        twin = LearnerTwinService.create_or_replace_twin(db=db, onboarding_data=twin_input)
    finally:
        db.close()

    # 2. Skill Gap Engine
    goal_title = (
        twin.goal.title if twin.goal and twin.goal.title
        else (twin.goal.domain if twin.goal and twin.goal.domain else "AI Engineer")
    )
    gap_skills = [
        SGSkillInput(name=s.name, mastery=s.mastery, confidence=s.confidence, source=s.source)
        for s in twin.skills
    ]
    gap_req = SkillGapAnalysisRequest(
        learner_id=twin.learner_id,
        goal=goal_title,
        skills=gap_skills,
        experience=twin.experience.model_dump(exclude_none=True) if twin.experience else None,
        preferences=twin.preferences.model_dump(exclude_none=True) if twin.preferences else None,
        constraints=twin.constraints.model_dump(exclude_none=True) if twin.constraints else None,
    )
    gap_res = SkillGapService.analyze_skill_gap(gap_req)

    # 3. Path Planner
    planner_mastered = [
        PPMasteredSkillInput(skill=m.skill, mastery=m.mastery, required=m.required)
        for m in gap_res.mastered_skills
    ]
    planner_gaps = [
        PPSkillGapInput(
            skill=g.skill,
            current_mastery=g.current_mastery,
            required_mastery=g.required_mastery,
            gap=g.gap,
            importance=g.importance,
            priority=g.priority,
        )
        for g in gap_res.skill_gaps
    ]
    weekly_hours = (
        twin.constraints.weekly_hours if twin.constraints and twin.constraints.weekly_hours
        else 6.0
    )
    planner_req = PathPlannerRequest(
        learner_id=twin.learner_id,
        goal=gap_res.goal,
        mastered_skills=planner_mastered,
        skill_gaps=planner_gaps,
        weekly_hours=weekly_hours,
        overall_gap=gap_res.overall_gap,
    )
    path_res = PathPlannerService.generate_path(planner_req)

    # Compute overall readiness percentage (100 - overall_gap %)
    readiness = max(10, min(95, int((1.0 - gap_res.overall_gap) * 100)))

    # Personalization summary
    exp_role = twin.experience.current_role if twin.experience and twin.experience.current_role else "Developer"
    exp_years = (
        f"{int(twin.experience.years)} years"
        if twin.experience and twin.experience.years is not None
        else "2 years"
    )
    style = (
        twin.preferences.learning_style.replace("_", " ").title()
        if twin.preferences and twin.preferences.learning_style
        else "Project-based"
    )

    explanation = _generate_explanation(
        goal=goal_title,
        mastered=gap_res.mastered_skills,
        milestones=path_res.path.milestones,
    )

    return JourneyResponse(
        learner_id=twin.learner_id,
        goal=goal_title,
        learner_twin=twin,
        skill_gap=gap_res,
        path_planner=path_res,
        readiness_percentage=readiness,
        explanation=explanation,
        personalization_summary=PersonalizationSummary(
            experience=f"{exp_role} · {exp_years}",
            target_role=goal_title,
            learning_style=style,
            weekly_hours=weekly_hours,
        ),
    )


# Serve the built React app when `frontend/dist` exists. API routes are defined
# above this mount, so they continue to resolve before the SPA fallback.
if FRONTEND_DIST_DIR.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST_DIR, html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
