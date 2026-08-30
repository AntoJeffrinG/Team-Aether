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

from .schemas import (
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
    "full stack developer": ["HTML & CSS", "JavaScript", "TypeScript", "React", "Node.js", "REST APIs", "SQL", "Database Design", "Application Deployment"],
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
    "full stack": "full stack developer",
    "fullstack": "full stack developer",
    "full stack developer": "full stack developer",
    "fullstack developer": "full stack developer",
    "frontend engineer": "full stack developer",
    "frontend developer": "full stack developer",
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


def _title_from_goal_key(goal_key: str) -> str:
    overrides = {
        "ai engineer": "AI Engineer",
        "ml engineer": "ML Engineer",
        "mlops engineer": "MLOps Engineer",
        "data scientist": "Data Scientist",
        "data engineer": "Data Engineer",
        "software developer": "Software Developer",
        "full stack developer": "Full Stack Developer",
        "backend engineer": "Backend Engineer",
        "cloud architect": "Cloud Architect",
    }
    return overrides.get(goal_key, goal_key.title())


def _detect_goal_title(message: str, current_profile: LearnerProfile) -> str | None:
    if current_profile.goal and current_profile.goal.title:
        return current_profile.goal.title

    lowered = message.lower()
    for alias, canonical in sorted(GOAL_ALIASES.items(), key=lambda item: len(item[0]), reverse=True):
        if re.search(rf"(?<![a-z0-9]){re.escape(alias)}(?![a-z0-9])", lowered):
            return _title_from_goal_key(canonical)

    return None


def _domain_for_goal(goal_title: str | None) -> str | None:
    if not goal_title:
        return None

    lowered = goal_title.lower()
    if any(token in lowered for token in ("ai", "ml", "data scientist", "mlops")):
        return "Artificial Intelligence"
    if "data engineer" in lowered:
        return "Data Engineering"
    if "cloud" in lowered:
        return "Cloud Engineering"
    if "full stack" in lowered or "frontend" in lowered:
        return "Full Stack Web Development"
    if "backend" in lowered or "software" in lowered:
        return "Software Engineering"
    return "Technology"


def _infer_experience(message: str, current_profile: LearnerProfile) -> ExperienceProfile | None:
    lowered = message.lower()
    existing = current_profile.experience

    years = existing.years if existing else None
    years_match = re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years|year|yrs|yr)\b", lowered)
    if years_match:
        years = float(years_match.group(1))

    current_role = existing.current_role if existing else None
    role_patterns = [
        (r"\b(student|college student|learner)\b", "Student"),
        (r"\b(intern)\b", "Intern"),
        (r"\b(data analyst)\b", "Data Analyst"),
        (r"\b(data scientist)\b", "Data Scientist"),
        (r"\b(frontend developer|frontend engineer)\b", "Frontend Developer"),
        (r"\b(backend developer|backend engineer)\b", "Backend Developer"),
        (r"\b(software engineer|software developer|developer)\b", "Developer"),
    ]
    for pattern, label in role_patterns:
        if re.search(pattern, lowered):
            current_role = label
            break

    level = existing.level if existing else None
    if any(word in lowered for word in ("complete beginner", "beginner", "starting from scratch", "no experience", "new to")):
        level = "beginner"
        if years is None:
            years = 0.0
    elif any(word in lowered for word in ("advanced", "senior", "lead", "expert")):
        level = "advanced"
    elif any(word in lowered for word in ("intermediate", "comfortable", "worked with", "experience")):
        level = "intermediate"

    if years is not None and not level:
        if years < 1:
            level = "beginner"
        elif years >= 5:
            level = "advanced"
        else:
            level = "intermediate"

    if not any([current_role, years is not None, level]):
        return None

    return ExperienceProfile(
        current_role=current_role or "Learner",
        years=years,
        level=level or "intermediate",
    )


def _extract_weekly_hours(message: str, current_profile: LearnerProfile) -> float | None:
    existing_hours = (
        current_profile.constraints.weekly_hours
        if current_profile.constraints and current_profile.constraints.weekly_hours is not None
        else None
    )

    lowered = message.lower()
    patterns = [
        r"(\d+(?:\.\d+)?)\s*(?:hours|hour|hrs|hr|h)\s*(?:a\s*)?(?:per\s*)?(?:week|weekly)\b",
        r"(?:week|weekly)\D{0,12}(\d+(?:\.\d+)?)\s*(?:hours|hour|hrs|hr|h)?",
        r"(\d+(?:\.\d+)?)\s*(?:hours|hour|hrs|hr|h)\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, lowered)
        if match:
            hours = float(match.group(1))
            return max(1.0, min(80.0, hours))

    return existing_hours


def _extract_learning_style(message: str, current_profile: LearnerProfile) -> PreferencesProfile | None:
    existing = current_profile.preferences
    lowered = message.lower()

    style = existing.learning_style if existing else None
    preferred_content = list(existing.preferred_content) if existing else []

    if any(token in lowered for token in ("project", "hands-on", "hands on", "build", "lab", "practice")):
        style = "project_based"
        preferred_content = list(dict.fromkeys(preferred_content + ["projects", "labs"]))
    elif any(token in lowered for token in ("video", "youtube", "course", "lecture")):
        style = "video_based"
        preferred_content = list(dict.fromkeys(preferred_content + ["videos"]))
    elif any(token in lowered for token in ("read", "reading", "docs", "documentation", "book", "article")):
        style = "reading_based"
        preferred_content = list(dict.fromkeys(preferred_content + ["documentation"]))

    if not style:
        return None

    return PreferencesProfile(learning_style=style, preferred_content=preferred_content)


def _infer_skill_level(window: str) -> float:
    if any(token in window for token in ("no experience", "never used", "don't know", "do not know", "zero")):
        return 0.1
    if any(token in window for token in ("complete beginner", "beginner", "basic", "learning")):
        return 0.25
    if any(token in window for token in ("advanced", "expert", "senior", "strong", "proficient")):
        return 0.85
    if any(token in window for token in ("intermediate", "comfortable", "worked with", "experience", "good")):
        return 0.65
    return 0.5


def _extract_skills(message: str, current_profile: LearnerProfile, goal_title: str | None) -> list[SkillItem]:
    lowered = message.lower()
    aliases_by_skill: Dict[str, List[str]] = {
        "Python": ["python", "python3"],
        "SQL": ["sql", "postgres", "mysql", "sqlite"],
        "Mathematics": ["math", "maths", "mathematics", "linear algebra", "calculus"],
        "Statistics": ["statistics", "stats", "probability"],
        "Machine Learning": ["machine learning", "ml", "scikit", "sklearn"],
        "Deep Learning": ["deep learning", "neural network", "pytorch", "tensorflow"],
        "LLM Fundamentals": ["llm", "llms", "large language model", "transformer"],
        "RAG": ["rag", "retrieval augmented generation", "vector search"],
        "MLOps": ["mlops", "model deployment", "model monitoring"],
        "Docker": ["docker", "container"],
        "Kubernetes": ["kubernetes", "k8s"],
        "Cloud Deployment": ["cloud", "aws", "gcp", "azure"],
        "Application Deployment": ["deployment", "deploy", "vercel", "netlify", "render"],
        "Linux": ["linux", "shell", "bash"],
        "CI/CD": ["ci/cd", "cicd", "github actions", "jenkins"],
        "HTML & CSS": ["html", "css", "tailwind", "bootstrap"],
        "JavaScript": ["javascript", "js"],
        "TypeScript": ["typescript", "ts"],
        "React": ["react", "reactjs", "next.js", "nextjs"],
        "Node.js": ["node", "node.js", "express"],
        "REST APIs": ["rest api", "rest apis", "api", "apis", "fastapi"],
        "Data Pipelines": ["data pipeline", "data pipelines", "etl"],
        "Distributed Computing": ["spark", "distributed computing", "hadoop"],
        "Database Design": ["database design", "schema design", "db design"],
        "System Design": ["system design", "architecture"],
        "Data Visualization": ["data visualization", "visualization", "tableau", "power bi"],
        "Data Structures & Algorithms": ["dsa", "data structures", "algorithms"],
        "Git": ["git", "github"],
        "Security & Networking": ["security", "networking"],
    }

    extracted: Dict[str, SkillItem] = {}
    for skill_name, aliases in aliases_by_skill.items():
        for alias in sorted(aliases, key=len, reverse=True):
            match = re.search(rf"(?<![a-z0-9]){re.escape(alias)}(?![a-z0-9])", lowered)
            if match:
                start = max(0, match.start() - 42)
                end = min(len(lowered), match.end() + 42)
                level = _infer_skill_level(lowered[start:end])
                extracted[skill_name] = SkillItem(name=skill_name, level=level, source="self_reported")
                break

    if not extracted and goal_title and any(token in lowered for token in ("complete beginner", "beginner", "starting from scratch", "no experience", "new to this")):
        for skill_name in _get_required_skills_for_goal(goal_title)[:3]:
            extracted[skill_name] = SkillItem(name=skill_name, level=0.1, source="self_reported")

    return list(extracted.values())


def _completion_score(
    goal_title: str | None,
    experience: ExperienceProfile | None,
    skills_count: int,
    preferences: PreferencesProfile | None,
    weekly_hours: float | None,
) -> int:
    score = 0
    if goal_title:
        score += 25
    if experience and (experience.level or experience.years is not None or experience.current_role):
        score += 20
    if skills_count > 0:
        score += 25
    if weekly_hours is not None:
        score += 15
    if preferences and preferences.learning_style:
        score += 15
    return max(20, min(100, score))


def _heuristic_extraction(user_message: str, current_profile: LearnerProfile) -> OnboardingExtraction:
    goal_title = _detect_goal_title(user_message, current_profile)
    goal_obj = (
        GoalProfile(title=goal_title, domain=_domain_for_goal(goal_title), target_level="job_ready")
        if goal_title
        else None
    )

    exp_obj = _infer_experience(user_message, current_profile)
    extracted_skills = _extract_skills(user_message, current_profile, goal_title)
    pref_obj = _extract_learning_style(user_message, current_profile)
    weekly_hours = _extract_weekly_hours(user_message, current_profile)
    constraints_obj = (
        ConstraintsProfile(
            weekly_hours=weekly_hours,
            deadline=current_profile.constraints.deadline if current_profile.constraints else None,
        )
        if weekly_hours is not None
        else None
    )

    merged_experience = exp_obj or current_profile.experience
    merged_preferences = pref_obj or current_profile.preferences
    merged_weekly_hours = weekly_hours
    if merged_weekly_hours is None and current_profile.constraints:
        merged_weekly_hours = current_profile.constraints.weekly_hours
    merged_skill_names = set(current_profile.skills.keys()) | {s.name for s in extracted_skills}

    completion_percentage = _completion_score(
        goal_title=goal_title,
        experience=merged_experience,
        skills_count=len(merged_skill_names),
        preferences=merged_preferences,
        weekly_hours=merged_weekly_hours,
    )

    required_skills = _get_required_skills_for_goal(goal_title)
    if not goal_title:
        assistant_message = "I can build your learning route once I know the destination. Which role or domain are you targeting?"
        is_complete = False
    elif not merged_skill_names:
        sample_skills = ", ".join(required_skills[:4]) if required_skills else "the main tools for that role"
        assistant_message = f"Great, {goal_title} is a clear target. How comfortable are you today with {sample_skills}?"
        is_complete = False
    elif not merged_experience:
        assistant_message = "I have your goal and skill baseline. What is your current role or experience level?"
        is_complete = False
    elif merged_weekly_hours is None:
        assistant_message = "Nice, your baseline is taking shape. How many hours per week can you realistically commit?"
        is_complete = False
    elif not (merged_preferences and merged_preferences.learning_style):
        assistant_message = "Almost ready. Do you prefer learning through hands-on projects, videos, or reading documentation?"
        is_complete = False
    else:
        assistant_message = "Got it! I now have a clear picture of your target role, baseline skills, schedule, and learning style. Let's construct your personalized learning route."
        completion_percentage = 100
        is_complete = True

    return OnboardingExtraction(
        assistant_message=assistant_message,
        goal=goal_obj,
        experience=exp_obj,
        skills=extracted_skills,
        preferences=pref_obj,
        constraints=constraints_obj,
        completion_percentage=completion_percentage,
        onboarding_complete=is_complete,
    )


# ── Main Handler ──────────────────────────────────────────────────────────────

async def handle_message(session_id: str, user_message: str) -> ChatResponse:
    session = _get_session(session_id)
    current_profile: LearnerProfile = session["profile"]

    # Pre-detect goal from current profile or incoming message if not yet set
    goal_title = _detect_goal_title(user_message, current_profile)

    full_messages = session["messages"] + [{"role": "user", "content": user_message}]

    # Call Live LLM with Goal-Aware Prompting
    raw_json, error = await _call_llm_inference(full_messages, current_profile, goal_title)

    if not raw_json:
        logger.info("Using local heuristic extraction engine for onboarding")
        extraction = _heuristic_extraction(user_message, current_profile)
    else:
        try:
            extraction = _parse_extraction(raw_json, current_profile)
        except Exception as exc:
            logger.warning("LLM extraction payload was invalid, using local fallback: %s", exc)
            extraction = _heuristic_extraction(user_message, current_profile)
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
