"""
Aether onboarding service.

Handles:
  - In-memory session storage
  - Gemini API calls via google-genai SDK (JSON mode)
  - Profile merging (additive — never loses earlier data)
"""

from __future__ import annotations

import json
import logging
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import ValidationError

from schemas import (
    ChatResponse,
    ConstraintsProfile,
    ExperienceProfile,
    GoalProfile,
    LearnerProfile,
    OnboardingExtraction,
    PreferencesProfile,
    SkillEntry,
)

load_dotenv()
logger = logging.getLogger(__name__)
logging.getLogger("google_genai").setLevel(logging.ERROR)
logging.getLogger("httpx").setLevel(logging.ERROR)

# ── Gemini client ─────────────────────────────────────────────────────────────

_client = genai.Client(api_key=os.getenv("LLM_API_KEY", ""))
_MODEL_NAME = os.getenv("LLM_MODEL", "gemini-3.6-flash")

_SYSTEM_PROMPT = """You are Aether — a friendly, intelligent learning mentor.
Your job: have a SHORT natural conversation to understand a new learner's goals and background.

RULES:
1. Ask ONLY ONE question per reply. Never stack questions.
2. Never re-ask something already answered.
3. Keep replies to 1–3 sentences + one question.
4. Do NOT recommend courses or create learning paths yet.
5. Stop when you have enough info (see COMPLETION below).

COLLECT (in any natural order):
  - goal         → target role / domain          (20%)
  - experience   → background + years            (20%)
  - skills       → at least one skill mentioned  (20%)
  - weekly_hours → hours per week available      (20%)
  - learning_style → how they prefer to learn   (20%)

COMPLETION:
  Set onboarding_complete = true when ALL 5 are known (completion_percentage >= 80).
  Final assistant_message: "Perfect. I have a good picture of where you're starting from. Let me put that together for you."

SKILL SCORING (self_reported, 0.0–1.0):
  expert/very strong → ~0.9 | comfortable/solid → ~0.7–0.8
  some/basic → 0.4–0.5 | learning/beginner → 0.2–0.3 | never used → 0.0–0.1

OUTPUT: Return ONLY a valid JSON object — no markdown, no prose outside it:
{
  "assistant_message": "<your reply>",
  "goal": { "title": null, "domain": null, "target_level": null },
  "experience": { "current_role": null, "years": null, "level": null },
  "skills": [{ "name": "Python", "level": 0.8, "source": "self_reported" }],
  "preferences": { "learning_style": null, "preferred_content": [] },
  "constraints": { "weekly_hours": null, "deadline": null },
  "missing_information": ["experience", "skills", "weekly_hours", "learning_style"],
  "completion_percentage": 20,
  "onboarding_complete": false
}
Return the FULL accumulated profile each turn. Use null for unknown fields."""

# ── In-memory sessions ────────────────────────────────────────────────────────

_sessions: dict[str, dict] = {}


def _get_session(session_id: str) -> dict:
    if session_id not in _sessions:
        _sessions[session_id] = {"messages": [], "profile": LearnerProfile()}
    return _sessions[session_id]


# ── Main handler ──────────────────────────────────────────────────────────────

async def handle_message(session_id: str, user_message: str) -> ChatResponse:
    session = _get_session(session_id)
    current_profile: LearnerProfile = session["profile"]

    # Build conversation history for Gemini
    history = [
        types.Content(
            role="model" if m["role"] == "assistant" else "user",
            parts=[types.Part.from_text(text=m["content"])],
        )
        for m in session["messages"]
    ]

    # Inject current profile state alongside the user's message
    context = (
        f"[CURRENT PROFILE]\n{current_profile.model_dump_json(indent=2)}\n\n"
        f"[USER]: {user_message}"
    )

    config = types.GenerateContentConfig(
        system_instruction=_SYSTEM_PROMPT,
        response_mime_type="application/json",
        temperature=0.4,
        top_p=0.9,
    )

    try:
        response = await _client.aio.models.generate_content(
            model=_MODEL_NAME,
            contents=history + [types.Content(role="user", parts=[types.Part.from_text(text=context)])],
            config=config,
        )
        raw = response.text.strip()
    except Exception as exc:
        logger.error("Gemini error: %s", exc)
        raw = "{}"

    extraction = _parse(raw, current_profile)
    updated_profile = _merge(current_profile, extraction)

    session["messages"] += [
        {"role": "user", "content": user_message},
        {"role": "assistant", "content": extraction.assistant_message},
    ]
    session["profile"] = updated_profile

    return ChatResponse(
        session_id=session_id,
        message=extraction.assistant_message,
        profile=updated_profile,
        completion_percentage=extraction.completion_percentage,
        onboarding_complete=extraction.onboarding_complete,
    )


# ── Helpers ───────────────────────────────────────────────────────────────────

def _parse(raw: str, current: LearnerProfile) -> OnboardingExtraction:
    if raw.startswith("```"):
        raw = "\n".join(l for l in raw.splitlines() if not l.startswith("```")).strip()
    try:
        data = json.loads(raw)
        return OnboardingExtraction.model_validate(data)
    except (json.JSONDecodeError, ValidationError) as exc:
        logger.error("Parse error: %s | raw: %.300s", exc, raw)
        return OnboardingExtraction(
            assistant_message="Sorry, I had a small hiccup — could you say that again?",
            goal=current.goal, experience=current.experience, skills=[],
            preferences=current.preferences, constraints=current.constraints,
            missing_information=[], completion_percentage=0, onboarding_complete=False,
        )


def _merge(existing: LearnerProfile, ext: OnboardingExtraction) -> LearnerProfile:
    def _goal():
        e, n = existing.goal, ext.goal
        if not n: return e
        if not e: return n
        return GoalProfile(title=n.title or e.title, domain=n.domain or e.domain,
                           target_level=n.target_level or e.target_level)

    def _exp():
        e, n = existing.experience, ext.experience
        if not n: return e
        if not e: return n
        return ExperienceProfile(current_role=n.current_role or e.current_role,
                                 years=n.years if n.years is not None else e.years,
                                 level=n.level or e.level)

    def _skills():
        merged = dict(existing.skills)
        for s in ext.skills:
            merged[s.name] = SkillEntry(level=s.level, source=s.source)
        return merged

    def _prefs():
        e, n = existing.preferences, ext.preferences
        if not n: return e
        if not e: return n
        return PreferencesProfile(learning_style=n.learning_style or e.learning_style,
                                  preferred_content=n.preferred_content or e.preferred_content)

    def _constraints():
        e, n = existing.constraints, ext.constraints
        if not n: return e
        if not e: return n
        return ConstraintsProfile(
            weekly_hours=n.weekly_hours if n.weekly_hours is not None else e.weekly_hours,
            deadline=n.deadline or e.deadline)

    return LearnerProfile(goal=_goal(), experience=_exp(), skills=_skills(),
                          preferences=_prefs(), constraints=_constraints())
