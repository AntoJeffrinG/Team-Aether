"""
Aether Onboarding Service — Goal-First Dynamic Adaptive Engine

Features:
  - Goal-First Discovery: Always starts by discovering what the learner wants to achieve/become.
  - Role-Specific Skill Taxonomy: Dynamically maps learner goals (e.g. AI Engineer, MLOps, Data Scientist)
    to the required industry skill competencies from SkillGapEngine.
  - Dynamic Leading Probes: Asks targeted, intelligent leading questions about required role competencies
    rather than a fixed generic script.
  - Active Listening & Q&A: Thoughtfully answers any user questions or doubts first before continuing.
  - Adaptive Stopping Condition: Concludes naturally when sufficient baseline clarity is achieved.
  - Live 120B Inference: Powered by Groq ultra-fast LPU inference (openai/gpt-oss-120b).
"""

from __future__ import annotations

import json
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List

import httpx
from dotenv import load_dotenv

from schemas import (
    ChatResponse,
    ConstraintsProfile,
    ExperienceProfile,
    GoalProfile,
    LearnerProfile,
    OnboardingExtraction,
    PreferencesProfile,
    SkillEntry,
    SkillItem,
)

_env_path = Path(__file__).parent / ".env"
if _env_path.exists():
    load_dotenv(_env_path)
else:
    load_dotenv()

logger = logging.getLogger(__name__)
logging.getLogger("httpx").setLevel(logging.WARNING)

# ── Configuration ─────────────────────────────────────────────────────────────

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-120b")
FALLBACK_MODELS = ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b", "groq/compound"]

# ── Role Skill Taxonomy ───────────────────────────────────────────────────────

ROLE_SKILL_REQUIREMENTS: Dict[str, List[str]] = {
    "ai engineer": ["Python", "Mathematics", "Machine Learning", "Deep Learning", "SQL", "LLM Fundamentals", "RAG", "MLOps", "Cloud Deployment"],
    "ml engineer": ["Python", "Machine Learning", "Deep Learning", "MLOps", "Docker", "Cloud Deployment"],
    "mlops engineer": ["Python", "Linux", "Docker", "Kubernetes", "CI/CD", "Machine Learning", "MLOps", "Cloud Deployment"],
    "data scientist": ["Python", "Statistics", "SQL", "Machine Learning", "Data Visualization"],
    "data engineer": ["Python", "SQL", "Data Pipelines", "Distributed Computing", "Database Design", "Cloud Deployment"],
    "software developer": ["Python", "Data Structures & Algorithms", "Git", "SQL", "REST APIs"],
    "backend engineer": ["Python", "SQL", "REST APIs", "Docker", "System Design", "Database Design"],
    "cloud architect": ["Linux", "Cloud Deployment", "Docker", "Kubernetes", "System Design", "Security & Networking"],
}

GOAL_ALIASES: Dict[str, str] = {
    "ai engineer": "ai engineer",
    "artificial intelligence": "ai engineer",
    "ai developer": "ai engineer",
    "machine learning engineer": "ml engineer",
    "ml engineer": "ml engineer",
    "mle": "ml engineer",
    "mlops engineer": "mlops engineer",
    "mlops": "mlops engineer",
    "data scientist": "data scientist",
    "data science": "data scientist",
    "data engineer": "data engineer",
    "software developer": "software developer",
    "software engineer": "software developer",
    "swe": "software developer",
    "backend engineer": "backend engineer",
    "backend developer": "backend engineer",
    "cloud architect": "cloud architect",
    "cloud engineer": "cloud architect",
    "devops engineer": "mlops engineer",
}


def _get_required_skills_for_goal(goal_title: str | None) -> list[str]:
    if not goal_title or not str(goal_title).strip():
        return []
    normalized = goal_title.strip().lower()
    canonical_goal = GOAL_ALIASES.get(normalized, normalized)
    return ROLE_SKILL_REQUIREMENTS.get(canonical_goal, [])


# ── System Prompt Generator ───────────────────────────────────────────────────

def _build_system_prompt(goal_title: str | None, current_profile: LearnerProfile) -> str:
    required_skills = _get_required_skills_for_goal(goal_title)
    known_skills = list(current_profile.skills.keys())
    unprobed_skills = [s for s in required_skills if s.lower() not in [k.lower() for k in known_skills]]

    goal_section = f"""TARGET GOAL: {goal_title}
INDUSTRY-REQUIRED SKILLS FOR THIS GOAL: {", ".join(required_skills) if required_skills else "To be identified based on role"}
SKILLS ALREADY ASSESSED: {", ".join(known_skills) if known_skills else "None yet"}
HIGH-PRIORITY UNPROBED SKILLS: {", ".join(unprobed_skills) if unprobed_skills else "All core skills probed"}""" if goal_title else """TARGET GOAL: NOT YET SPECIFIED
FIRST PRIORITY: Ask the learner what role, career transition, or skill domain they are hoping to achieve (e.g. AI Engineer, Full Stack, Data Science, etc.). Do NOT assume any specific programming language or skill until the goal is known!"""

    return f"""You are Aether — an empathetic, knowledgeable, and intelligent AI learning mentor.
Your role: conduct a genuinely helpful, two-way conversation with the learner to understand their dream goal and background, answer their questions, and assess their baseline readiness for their personalized learning path.

{goal_section}

CONVERSATIONAL RULES & LISTENING STRATEGY:
1. ALWAYS LISTEN & ANSWER THE USER FIRST:
   - If the user asks ANY question (e.g., "What does this role do?", "Should I learn PyTorch or TensorFlow?", "Is math necessary?", "What resources do you suggest?"), ALWAYS give a clear, insightful, and helpful answer first.
   - If they have doubts, hesitations, or share a story, acknowledge it warmly with mentor-level advice.
   - Never ignore what the user said or asked.
2. DUAL-PURPOSE NATURAL FLOW:
   - If goal is unknown: Welcome them warmly and ask what they want to achieve or become.
   - If goal is known: Ask ONE leading question about their experience with 1 or 2 of the UNPROBED SKILLS for that goal (e.g. asking whether they've worked with neural networks, container tools, or if they are starting from scratch).
   - If the user mentions they are a complete beginner in something, validate them supportively and move forward without drilling them.
   - Also capture their background/years, weekly time availability, and preferred learning style (hands-on projects, videos, etc.).
3. ADAPTIVE COMPLETION:
   - When you have a clear picture of their goal, experience level, core skill baseline, weekly hours, and learning style:
     * Set onboarding_complete = true
     * Set completion_percentage = 100
     * Set assistant_message = "Got it! I now have a crystal clear picture of your background and goals. Let's construct your personalized learning route."
     * Do NOT end your message with a question mark when completing.
   - While still inquiring or asking questions:
     * Set onboarding_complete = false
     * Keep completion_percentage between 20 and 85

STRICT OUTPUT FORMAT:
You MUST reply strictly with a valid JSON object matching this schema:
{{
  "assistant_message": "<your thoughtful answer to the user + your single follow-up leading question>",
  "goal": {{ "title": "{goal_title or '<target role>'}", "domain": "<domain>", "target_level": "<beginner|intermediate|advanced>" }},
  "experience": {{ "current_role": "<e.g. Software Developer>", "years": <number or null>, "level": "<beginner|intermediate|advanced>" }},
  "skills": [
    {{ "name": "<Skill Name>", "level": <float 0.0 to 1.0>, "source": "self_reported" }}
  ],
  "preferences": {{ "learning_style": "<project_based|video_based|reading_based>", "preferred_content": [] }},
  "constraints": {{ "weekly_hours": <float hours/week or null>, "deadline": null }},
  "missing_information": ["<dimensions still needed>"],
  "completion_percentage": <int 20 to 100>,
  "onboarding_complete": <true or false>
}}"""

# ── In-Memory Sessions ────────────────────────────────────────────────────────

_sessions: dict[str, dict] = {}


def _get_session(session_id: str) -> dict:
    if session_id not in _sessions:
        _sessions[session_id] = {"messages": [], "profile": LearnerProfile()}
    return _sessions[session_id]


# ── Live LLM Inference ────────────────────────────────────────────────────────

async def _call_llm_inference(
    messages: list[dict[str, str]],
    current_profile: LearnerProfile,
    goal_title: str | None,
) -> tuple[str | None, str | None]:
    """Invokes the live LLM with role-specific context and unprobed skills."""
    if not GROQ_API_KEY:
        logger.error("GROQ_API_KEY is not set in environment.")
        return None, "GROQ_API_KEY missing"

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    system_prompt = _build_system_prompt(goal_title, current_profile)
    api_messages = [{"role": "system", "content": system_prompt}]

    for m in messages[:-1]:
        api_messages.append({"role": m["role"], "content": m["content"]})

    # Latest user turn with accumulated profile injection
    latest_user_text = messages[-1]["content"] if messages else ""
    enriched_user_text = (
        f"[CURRENT ACCUMULATED PROFILE]:\n{current_profile.model_dump_json(indent=2)}\n\n"
        f"[LEARNER SAYS]: {latest_user_text}\n\n"
        f"Remember: Output ONLY valid JSON matching the schema with 1 focused leading question."
    )
    api_messages.append({"role": "user", "content": enriched_user_text})

    models_to_try = [DEFAULT_MODEL] + [m for m in FALLBACK_MODELS if m != DEFAULT_MODEL]

    async with httpx.AsyncClient(timeout=30.0) as client:
        for model in models_to_try:
            payload = {
                "model": model,
                "messages": api_messages,
                "temperature": 0.3,
                "response_format": {"type": "json_object"},
            }
            try:
                resp = await client.post(GROQ_API_URL, json=payload, headers=headers)
                if resp.status_code == 200:
                    data = resp.json()
                    content = data["choices"][0]["message"]["content"]
                    return content, None
                else:
                    logger.warning("Groq model %s returned HTTP %d: %s", model, resp.status_code, resp.text[:200])
            except Exception as exc:
                logger.warning("Groq model %s request failed: %s", model, exc)

    return None, "All live LLM model attempts failed"


# ── Main Handler ──────────────────────────────────────────────────────────────

async def handle_message(session_id: str, user_message: str) -> ChatResponse:
    session = _get_session(session_id)
    current_profile: LearnerProfile = session["profile"]

    # Pre-detect goal from current profile or incoming message if not yet set
    goal_title = current_profile.goal.title if (current_profile.goal and current_profile.goal.title) else None
    if not goal_title:
        msg_lower = user_message.lower()
        for k in GOAL_ALIASES:
            if k in msg_lower:
                goal_title = k.title()
                break

    full_messages = session["messages"] + [{"role": "user", "content": user_message}]

    # Call Live LLM with Goal-Aware Prompting
    raw_json, error = await _call_llm_inference(full_messages, current_profile, goal_title)

    if not raw_json:
        logger.error("LLM Generation Error: %s", error)
        return ChatResponse(
            session_id=session_id,
            message="I'm having trouble connecting to the AI engine right now. Please check your network or API credentials.",
            profile=current_profile,
            completion_percentage=20,
            onboarding_complete=False,
        )

    extraction = _parse_extraction(raw_json, current_profile)
    updated_profile = _merge_profiles(current_profile, extraction)

    # STRICT RULE: If the assistant is actively asking a question (contains '?'), it is NOT complete!
    msg_text = extraction.assistant_message.strip()
    is_asking_question = "?" in msg_text or msg_text.endswith("?")

    if is_asking_question:
        extraction.onboarding_complete = False
        extraction.completion_percentage = min(85, max(20, extraction.completion_percentage))
    elif extraction.onboarding_complete:
        extraction.completion_percentage = 100
        extraction.onboarding_complete = True
    else:
        # Check if LLM signaled completion without question
        if any(w in msg_text.lower() for w in ["got it", "perfect", "let's construct", "let us construct", "ready to build"]):
            extraction.onboarding_complete = True
            extraction.completion_percentage = 100

    session["messages"].append({"role": "user", "content": user_message})
    session["messages"].append({"role": "assistant", "content": extraction.assistant_message})
    session["profile"] = updated_profile

    return ChatResponse(
        session_id=session_id,
        message=extraction.assistant_message,
        profile=updated_profile,
        completion_percentage=extraction.completion_percentage,
        onboarding_complete=extraction.onboarding_complete,
    )


# ── Parser & Safe Normalizer ──────────────────────────────────────────────────

def _safe_float(val: Any, default: float = 0.5) -> float:
    if val is None:
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def _parse_extraction(raw: str, current: LearnerProfile) -> OnboardingExtraction:
    if raw.startswith("```"):
        raw = "\n".join(l for l in raw.splitlines() if not l.startswith("```")).strip()

    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("Extraction payload must be a JSON dictionary")

    # Skills normalization
    raw_skills = data.get("skills", [])
    normalized_skills = []
    if isinstance(raw_skills, dict):
        for k, v in raw_skills.items():
            if isinstance(v, dict):
                lvl = _safe_float(v.get("level"), 0.5)
                src = str(v.get("source", "self_reported"))
            else:
                lvl = _safe_float(v, 0.5)
                src = "self_reported"
            normalized_skills.append({"name": str(k), "level": min(1.0, max(0.0, lvl)), "source": src})
        data["skills"] = normalized_skills
    elif isinstance(raw_skills, list):
        for item in raw_skills:
            if isinstance(item, dict) and "name" in item and item["name"]:
                lvl = _safe_float(item.get("level"), 0.5)
                src = str(item.get("source", "self_reported"))
                normalized_skills.append({
                    "name": str(item["name"]),
                    "level": min(1.0, max(0.0, lvl)),
                    "source": src,
                })
            elif isinstance(item, str):
                normalized_skills.append({
                    "name": item,
                    "level": 0.5,
                    "source": "self_reported",
                })
        data["skills"] = normalized_skills

    # Clamped progress
    prog = _safe_float(data.get("completion_percentage"), 30.0)
    data["completion_percentage"] = int(min(100, max(0, prog)))

    if "onboarding_complete" not in data:
        data["onboarding_complete"] = data["completion_percentage"] >= 80

    if "assistant_message" not in data or not str(data["assistant_message"]).strip():
        data["assistant_message"] = "Tell me more about what role or skills you're hoping to achieve."

    return OnboardingExtraction.model_validate(data)


def _merge_profiles(existing: LearnerProfile, ext: OnboardingExtraction) -> LearnerProfile:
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
