"""
Aether Conversation Layer
-------------------------

Deterministic information extraction for the Aether learning platform.

This module converts a learner's natural-language message into structured
information that can be consumed by the Learner Intelligence layer.

Responsibilities:
    - goals
    - target roles
    - timelines
    - explicitly mentioned skills
    - self-reported skill levels
    - education
    - study year
    - work experience
    - learning preferences
    - study-time constraints
    - ambiguities
    - contradictions / uncertainties

This module DOES NOT:
    - verify competency
    - calculate skill-gap scores
    - recommend courses
    - generate learning paths
    - modify the Learner Twin directly

Important:
    A learner statement is treated as SELF-REPORTED evidence.
    Verification belongs to the Learner Intelligence layer.
"""

from __future__ import annotations

import re
from typing import Optional

from .schemas import (
    ConstraintContext,
    ConversationContext,
    ExperienceContext,
    GoalContext,
    Intent,
    PreferenceContext,
    SkillMention,
    Uncertainty,
)


# ============================================================================
# CANONICAL SKILLS
# ============================================================================

SKILL_ALIASES: dict[str, str] = {
    # AI / ML
    "machine learning": "Machine Learning",
    "ml": "Machine Learning",
    "deep learning": "Deep Learning",
    "dl": "Deep Learning",
    "artificial intelligence": "Artificial Intelligence",
    "ai": "Artificial Intelligence",
    "generative ai": "Generative AI",
    "genai": "Generative AI",
    "natural language processing": "Natural Language Processing",
    "nlp": "Natural Language Processing",
    "computer vision": "Computer Vision",
    "cv": "Computer Vision",
    "data science": "Data Science",
    "data analytics": "Data Analytics",
    "statistics": "Statistics",
    "statistical analysis": "Statistics",

    # Programming
    "python": "Python",
    "sql": "SQL",
    "java": "Java",
    "javascript": "JavaScript",
    "js": "JavaScript",
    "typescript": "TypeScript",
    "ts": "TypeScript",
    "c++": "C++",
    "cpp": "C++",
    "c#": "C#",
    "csharp": "C#",
    "go": "Go",
    "golang": "Go",
    "rust": "Rust",
    "php": "PHP",

    # Frameworks
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "keras": "Keras",
    "scikit-learn": "Scikit-learn",
    "sklearn": "Scikit-learn",

    # Data tools
    "power bi": "Power BI",
    "tableau": "Tableau",
    "excel": "Excel",
    "pandas": "Pandas",
    "numpy": "NumPy",

    # Engineering / Cloud
    "git": "Git",
    "github": "GitHub",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "aws": "AWS",
    "azure": "Azure",
    "gcp": "GCP",
}


# ============================================================================
# NUMBER WORDS
# ============================================================================

NUMBER_WORDS: dict[str, int] = {
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
}


ORDINAL_WORDS: dict[str, int] = {
    "first": 1,
    "second": 2,
    "third": 3,
    "fourth": 4,
    "fifth": 5,
    "sixth": 6,
    "seventh": 7,
    "eighth": 8,
    "ninth": 9,
    "tenth": 10,
}


# ============================================================================
# PROFICIENCY
# ============================================================================

LEVEL_PATTERNS: list[tuple[str, str]] = [
    (
        r"\b(?:very\s+)?advanced\b"
        r"|\bexpert\b"
        r"|\bhighly\s+proficient\b",
        "advanced",
    ),
    (
        r"\bstrong\b"
        r"|\bquite\s+good\b"
        r"|\bcomfortable\b"
        r"|\bproficient\b"
        r"|\bgood\s+at\b"
        r"|\bgood\s+with\b",
        "strong",
    ),
    (
        r"\bintermediate\b"
        r"|\bmoderate\b",
        "intermediate",
    ),
    (
        r"\bbasic\b"
        r"|\bbeginner\b"
        r"|\bjust\s+starting\b"
        r"|\bnew\s+to\b",
        "basic",
    ),
    (
        r"\bweak\b"
        r"|\bstruggle(?:s|d|ing)?\s+with\b"
        r"|\bnot\s+good\s+at\b"
        r"|\bpoor\s+at\b",
        "weak",
    ),
]


LEVEL_CONFIDENCE: dict[str, float] = {
    "advanced": 0.90,
    "strong": 0.88,
    "intermediate": 0.87,
    "basic": 0.86,
    "weak": 0.84,
}


# ============================================================================
# GOAL / ROLE ALIASES
# ============================================================================

GOAL_ALIASES: list[tuple[str, str]] = [
    (r"\bmachine learning engineer\b", "Machine Learning Engineer"),
    (r"\bml engineer\b", "Machine Learning Engineer"),
    (r"\bai engineer\b", "AI Engineer"),
    (r"\bartificial intelligence engineer\b", "AI Engineer"),
    (r"\bdata scientist\b", "Data Scientist"),
    (r"\bdata science\b", "Data Scientist"),
    (r"\bdata analyst\b", "Data Analyst"),
    (r"\bdata analytics\b", "Data Analyst"),
    (r"\bsoftware engineer\b", "Software Engineer"),
    (r"\bsoftware developer\b", "Software Developer"),
    (r"\bfull stack developer\b", "Full Stack Developer"),
    (r"\bfull[- ]stack engineer\b", "Full Stack Engineer"),
    (r"\bweb developer\b", "Web Developer"),
    (r"\bbackend developer\b", "Backend Developer"),
    (r"\bfrontend developer\b", "Frontend Developer"),
    (r"\bcybersecurity analyst\b", "Cybersecurity Analyst"),
    (r"\bcyber security analyst\b", "Cybersecurity Analyst"),
    (r"\bcloud engineer\b", "Cloud Engineer"),
    (r"\bcloud architect\b", "Cloud Architect"),
    (r"\bdevops engineer\b", "DevOps Engineer"),
    (r"\bdata engineer\b", "Data Engineer"),
    (r"\bai researcher\b", "AI Researcher"),
]


# ============================================================================
# PREFERENCES
# ============================================================================

PROJECT_PREFERENCE_PATTERNS: tuple[str, ...] = (
    r"\bi prefer .*projects?\b",
    r"\bi prefer practical projects?\b",
    r"\bi like projects?\b",
    r"\bi learn better through projects?\b",
    r"\bi prefer learning by building\b",
    r"\bi prefer hands[- ]on learning\b",
    r"\bi learn better by building\b",
    r"\bhands[- ]on projects?\b",
)


VIDEO_AVERSION_PATTERNS: tuple[str, ...] = (
    r"\bi don't like long videos?\b",
    r"\bi do not like long videos?\b",
    r"\bi dislike long videos?\b",
    r"\bvideos?\s+are\s+too\s+long\b",
    r"\bi prefer not to watch long videos?\b",
)


READING_PREFERENCE_PATTERNS: tuple[str, ...] = (
    r"\bi prefer reading\b",
    r"\bi like reading\b",
    r"\bi learn better through reading\b",
)


VIDEO_PREFERENCE_PATTERNS: tuple[str, ...] = (
    r"\bi prefer videos?\b",
    r"\bi like videos?\b",
    r"\bi learn better through videos?\b",
)


# ============================================================================
# NORMALIZATION
# ============================================================================

def normalize_text(text: str) -> str:
    """Normalize whitespace and capitalization."""

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    return re.sub(r"\s+", " ", text.strip().lower())


# ============================================================================
# HELPERS
# ============================================================================

def _convert_number_token(
    token: str,
    mapping: dict[str, int],
) -> Optional[int]:
    token = token.lower().strip()

    if token.isdigit():
        return int(token)

    return mapping.get(token)


def _first_match(
    patterns: tuple[str, ...],
    text: str,
) -> Optional[re.Match[str]]:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)

        if match:
            return match

    return None


def _capitalize_phrase(text: str) -> str:
    """
    Convert a generic extracted goal to readable title case.

    Handles common technical abbreviations.
    """

    words = text.split()

    result: list[str] = []

    special = {
        "ai": "AI",
        "ml": "ML",
        "sql": "SQL",
        "aws": "AWS",
        "gcp": "GCP",
        "cse": "CSE",
        "c++": "C++",
        "c#": "C#",
    }

    for word in words:
        cleaned = word.strip(".,!?;:")

        if cleaned.lower() in special:
            result.append(special[cleaned.lower()])
        else:
            result.append(cleaned.capitalize())

    return " ".join(result)


# ============================================================================
# GOAL EXTRACTION
# ============================================================================

def _extract_timeline(text: str) -> Optional[int]:
    """
    Extract a learning/career timeline in months.

    Examples:
        6 months
        six months
        within 6 months
        within six months
        in 6 months
        next 6 months
    """

    pattern = (
        r"\b(?:within|in|over|for\s+the\s+next|next)?\s*"
        r"(one|two|three|four|five|six|seven|eight|nine|ten|"
        r"eleven|twelve|\d+)\s+months?\b"
    )

    match = re.search(pattern, text, flags=re.IGNORECASE)

    if not match:
        return None

    return _convert_number_token(
        match.group(1),
        NUMBER_WORDS,
    )


def _clean_generic_goal(raw_goal: str) -> str:
    """
    Clean a generic career goal.

    Examples:
        "a cloud architect"
            -> "Cloud Architect"

        "an AI researcher"
            -> "AI Researcher"

        "the best cloud architect"
            -> "Cloud Architect"

        "best cloud architect"
            -> "Cloud Architect"
    """

    cleaned = raw_goal.strip()

    # Remove articles repeatedly.
    cleaned = re.sub(
        r"^(?:(?:a|an|the)\s+)+",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )

    # Remove subjective modifiers.
    cleaned = re.sub(
        r"^(?:(?:best|good|great|top|successful|professional|expert)\s+)+",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )

    # Remove leading career fillers.
    cleaned = re.sub(
        r"^(?:career\s+as\s+|role\s+as\s+)",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )

    # Remove timeline.
    cleaned = re.sub(
        r"\b(?:within|in|over|for\s+the\s+next|next)\s+"
        r"(?:one|two|three|four|five|six|seven|eight|nine|ten|"
        r"eleven|twelve|\d+)\s+months?\b",
        "",
        cleaned,
        flags=re.IGNORECASE,
    )

    # Stop at common continuation clauses.
    cleaned = re.split(
        r"\b(?:and|but)\s+"
        r"(?:i|i'm|i am|i'd|i would|i can|i prefer)\b",
        cleaned,
        maxsplit=1,
        flags=re.IGNORECASE,
    )[0]

    # Remove punctuation.
    cleaned = re.sub(r"\s+", " ", cleaned)
    cleaned = cleaned.strip(" .,!?:;")

    if not cleaned:
        return ""

    return _capitalize_phrase(cleaned)


def extract_goal(text: str) -> GoalContext:
    """Extract normalized goal, target role and timeline."""

    normalized = normalize_text(text)

    timeline_months = _extract_timeline(normalized)

    normalized_goal: Optional[str] = None
    target_role: Optional[str] = None

    # ------------------------------------------------------------------
    # Known roles
    # ------------------------------------------------------------------

    for pattern, canonical_goal in GOAL_ALIASES:

        if re.search(
            pattern,
            normalized,
            flags=re.IGNORECASE,
        ):
            normalized_goal = canonical_goal
            target_role = canonical_goal
            break

    # ------------------------------------------------------------------
    # Generic goals
    # ------------------------------------------------------------------

    if normalized_goal is None:

        generic_patterns = (
            r"\bi want to become\s+(.+?)(?=\.|,|;|$)",
            r"\bi want to be\s+(.+?)(?=\.|,|;|$)",
            r"\bmy goal is\s+(?:to\s+)?(.+?)(?=\.|,|;|$)",
            r"\bi'm aiming for\s+(.+?)(?=\.|,|;|$)",
            r"\bi am aiming for\s+(.+?)(?=\.|,|;|$)",
            r"\bi'd like to become\s+(.+?)(?=\.|,|;|$)",
            r"\bi would like to become\s+(.+?)(?=\.|,|;|$)",
            r"\bi want a career as\s+(?:an?\s+)?(.+?)(?=\.|,|;|$)",
            r"\bi want a role as\s+(?:an?\s+)?(.+?)(?=\.|,|;|$)",
        )

        for pattern in generic_patterns:

            match = re.search(
                pattern,
                normalized,
                flags=re.IGNORECASE,
            )

            if not match:
                continue

            candidate = _clean_generic_goal(
                match.group(1)
            )

            if candidate:
                normalized_goal = candidate
                target_role = candidate
                break

    confidence = 0.0

    if normalized_goal:

        known_role = any(
            re.search(
                pattern,
                normalized,
                flags=re.IGNORECASE,
            )
            for pattern, _ in GOAL_ALIASES
        )

        confidence = 0.95 if known_role else 0.80

    if timeline_months is not None:
        confidence = min(
            confidence + 0.03,
            0.98,
        )

    return GoalContext(
        raw_text=text,
        normalized_goal=normalized_goal,
        target_role=target_role,
        timeline_months=timeline_months,
        confidence=confidence,
    )


# ============================================================================
# SKILL EXTRACTION
# ============================================================================

def _find_skill_mentions(
    text: str,
) -> list[tuple[str, int, int]]:
    """
    Find canonical skills and character positions.

    Longer aliases are processed first so that:

        machine learning

    wins over:

        ml
    """

    matches: list[tuple[str, int, int]] = []

    aliases = sorted(
        SKILL_ALIASES.items(),
        key=lambda item: len(item[0]),
        reverse=True,
    )

    for alias, canonical_name in aliases:

        pattern = rf"(?<!\w){re.escape(alias)}(?!\w)"

        for match in re.finditer(
            pattern,
            text,
            flags=re.IGNORECASE,
        ):
            matches.append(
                (
                    canonical_name,
                    match.start(),
                    match.end(),
                )
            )

    # Earlier positions first.
    matches.sort(key=lambda item: item[1])

    # Remove overlapping matches.
    result: list[tuple[str, int, int]] = []

    occupied: list[tuple[int, int]] = []

    for skill, start, end in matches:

        overlap = any(
            start < other_end and end > other_start
            for other_start, other_end in occupied
        )

        if overlap:
            continue

        result.append(
            (
                skill,
                start,
                end,
            )
        )

        occupied.append(
            (
                start,
                end,
            )
        )

    return result


def _get_clause_before(
    text: str,
    position: int,
) -> str:
    """
    Return the local clause immediately before a skill.

    Sentence/conjunction boundaries prevent proficiency leakage.

    Example:

        comfortable with Python and basic SQL

    For SQL:

        basic

    is considered, not comfortable.
    """

    start = max(0, position - 100)

    before = text[start:position]

    # We want the closest meaningful conjunction boundary.
    boundaries = list(
        re.finditer(
            r"\b(?:and|but|while|whereas)\b",
            before,
            flags=re.IGNORECASE,
        )
    )

    if boundaries:

        last = boundaries[-1]

        after = before[last.end():]

        # If the segment after conjunction has a level,
        # it should dominate the previous clause.
        if _level_from_text(after):
            return after

    # Also isolate after sentence boundary.
    sentence_parts = re.split(
        r"[.!?;]",
        before,
    )

    return sentence_parts[-1]


def _get_clause_after(
    text: str,
    position: int,
) -> str:
    """
    Return a short local region after the skill.

    Stops at sentence boundaries and strong conjunctions.
    """

    end = min(
        len(text),
        position + 60,
    )

    after = text[position:end]

    after = re.split(
        r"[.!?;]",
        after,
        maxsplit=1,
    )[0]

    return after


def _level_from_text(
    text: str,
) -> Optional[tuple[str, float, int]]:
    """
    Find the first proficiency descriptor.

    Returns:
        level, confidence, position
    """

    candidates: list[tuple[int, str, float]] = []

    for pattern, level in LEVEL_PATTERNS:

        for match in re.finditer(
            pattern,
            text,
            flags=re.IGNORECASE,
        ):
            candidates.append(
                (
                    match.start(),
                    level,
                    LEVEL_CONFIDENCE[level],
                )
            )

    if not candidates:
        return None

    candidates.sort(key=lambda item: item[0])

    position, level, confidence = candidates[0]

    return (
        level,
        confidence,
        position,
    )


def _extract_level_near_skill(
    text: str,
    skill_start: int,
    skill_end: int,
) -> tuple[Optional[str], float]:
    """
    Associate the nearest explicit proficiency descriptor with a skill.

    This is clause-aware and deliberately prevents a proficiency level
    from one skill from being incorrectly copied to another.

    Examples:

        "comfortable with Python and basic SQL"
            Python -> strong
            SQL    -> basic

        "strong in Python and weak in statistics"
            Python     -> strong
            Statistics -> weak
    """

    before = _get_clause_before(
        text,
        skill_start,
    )

    after = _get_clause_after(
        text,
        skill_end,
    )

    candidates: list[tuple[int, str, float]] = []

    # --------------------------------------------------------------
    # BEFORE skill
    # --------------------------------------------------------------

    for pattern, level in LEVEL_PATTERNS:

        for match in re.finditer(
            pattern,
            before,
            flags=re.IGNORECASE,
        ):

            distance = len(before) - match.end()

            candidates.append(
                (
                    distance,
                    level,
                    LEVEL_CONFIDENCE[level],
                )
            )

    # --------------------------------------------------------------
    # AFTER skill
    # --------------------------------------------------------------

    for pattern, level in LEVEL_PATTERNS:

        for match in re.finditer(
            pattern,
            after,
            flags=re.IGNORECASE,
        ):

            distance = match.start()

            candidates.append(
                (
                    distance,
                    level,
                    LEVEL_CONFIDENCE[level],
                )
            )

    if not candidates:
        return None, 0.70

    candidates.sort(
        key=lambda item: item[0]
    )

    _, level, confidence = candidates[0]

    return level, confidence


def _extract_skill_mentions(
    text: str,
) -> list[SkillMention]:
    """
    Extract explicitly mentioned skills.

    Every skill is marked as self_report because the Conversation Layer
    does not verify competency.
    """

    matches = _find_skill_mentions(text)

    extracted: list[SkillMention] = []

    for skill_name, start, end in matches:

        level, confidence = _extract_level_near_skill(
            text,
            start,
            end,
        )

        extracted.append(
            SkillMention(
                name=skill_name,
                mentioned_level=level,
                source="self_report",
                confidence=confidence,
            )
        )

    # --------------------------------------------------------------
    # Deduplicate
    # --------------------------------------------------------------

    unique: dict[str, SkillMention] = {}

    for skill in extracted:

        existing = unique.get(skill.name)

        if existing is None:
            unique[skill.name] = skill
            continue

        # Prefer a mention with an explicit proficiency.
        if (
            existing.mentioned_level is None
            and skill.mentioned_level is not None
        ):
            unique[skill.name] = skill

        # Otherwise prefer higher-confidence evidence.
        elif (
            skill.mentioned_level is not None
            and skill.confidence > existing.confidence
        ):
            unique[skill.name] = skill

    return list(unique.values())


# ============================================================================
# EXPERIENCE EXTRACTION
# ============================================================================

def extract_experience(
    text: str,
) -> ExperienceContext:
    """Extract education, study year and work experience."""

    normalized = normalize_text(text)

    education: Optional[str] = None
    year_of_study: Optional[int] = None
    experience_level: Optional[str] = None
    years_of_experience: Optional[float] = None

    # Education
    if re.search(
        r"\b(cse|computer science)\b",
        normalized,
    ):
        education = "CSE"

    elif re.search(
        r"\binformation technology\b|\bit student\b",
        normalized,
    ):
        education = "Information Technology"

    elif re.search(
        r"\bengineering\b",
        normalized,
    ):
        education = "Engineering"

    # Numeric study year
    numeric_year = re.search(
        r"\b(\d+)\s*(?:st|nd|rd|th)[-\s]+year\b",
        normalized,
    )

    if numeric_year:
        year_of_study = int(
            numeric_year.group(1)
        )

    # Word study year
    if year_of_study is None:

        word_year = re.search(
            r"\b(first|second|third|fourth|fifth|sixth|"
            r"seventh|eighth|ninth|tenth)[-\s]+year\b",
            normalized,
        )

        if word_year:
            year_of_study = ORDINAL_WORDS[
                word_year.group(1)
            ]

    # Work experience
    experience_match = re.search(
        r"\b(\d+(?:\.\d+)?|one|two|three|four|five|six|seven|"
        r"eight|nine|ten|eleven|twelve)\s+years?"
        r"(?:\s+of)?\s+experience\b",
        normalized,
    )

    if experience_match:

        token = experience_match.group(1)

        if token in NUMBER_WORDS:
            years_of_experience = float(
                NUMBER_WORDS[token]
            )
        else:
            years_of_experience = float(token)

    # Experience level
    if re.search(
        r"\bstudent\b",
        normalized,
    ):
        experience_level = "student"

    elif re.search(
        r"\b(beginner|new to the field|starting out)\b",
        normalized,
    ):
        experience_level = "beginner"

    elif re.search(
        r"\b(working professional|professional|industry professional)\b",
        normalized,
    ):
        experience_level = "professional"

    elif years_of_experience is not None:
        experience_level = "experienced"

    confidence = 0.0

    if education:
        confidence = max(confidence, 0.88)

    if year_of_study is not None:
        confidence = max(confidence, 0.92)

    if experience_level:
        confidence = max(confidence, 0.82)

    if years_of_experience is not None:
        confidence = max(confidence, 0.90)

    return ExperienceContext(
        education=education,
        year_of_study=year_of_study,
        experience_level=experience_level,
        years_of_experience=years_of_experience,
        confidence=confidence,
    )


# ============================================================================
# PREFERENCE EXTRACTION
# ============================================================================

def extract_preferences(
    text: str,
) -> PreferenceContext:
    """Extract learning preferences."""

    normalized = normalize_text(text)

    preferred_content_types: list[str] = []
    avoided_content_types: list[str] = []

    learning_style: Optional[str] = None

    # Projects / hands-on
    if _first_match(
        PROJECT_PREFERENCE_PATTERNS,
        normalized,
    ):
        learning_style = "hands_on"

        if "projects" not in preferred_content_types:
            preferred_content_types.append("projects")

    # Videos
    if _first_match(
        VIDEO_PREFERENCE_PATTERNS,
        normalized,
    ):
        if "videos" not in preferred_content_types:
            preferred_content_types.append("videos")

    # Reading
    if _first_match(
        READING_PREFERENCE_PATTERNS,
        normalized,
    ):
        if "reading" not in preferred_content_types:
            preferred_content_types.append("reading")

    # Avoid videos
    if _first_match(
        VIDEO_AVERSION_PATTERNS,
        normalized,
    ):
        if "videos" not in avoided_content_types:
            avoided_content_types.append("videos")

    # General hands-on
    if re.search(
        r"\bhands[- ]on\b",
        normalized,
    ):
        learning_style = "hands_on"

    if re.search(
        r"\bpractical\b",
        normalized,
    ):
        learning_style = "hands_on"

    confidence = 0.0

    if learning_style:
        confidence = 0.90

    elif (
        preferred_content_types
        or avoided_content_types
    ):
        confidence = 0.85

    return PreferenceContext(
        learning_style=learning_style,
        preferred_content_types=preferred_content_types,
        avoided_content_types=avoided_content_types,
        preferred_session_minutes=None,
        confidence=confidence,
    )


# ============================================================================
# CONSTRAINT EXTRACTION
# ============================================================================

def extract_constraints(
    text: str,
) -> ConstraintContext:
    """Extract available learning time and deadline."""

    normalized = normalize_text(text)

    available_hours_per_week: Optional[float] = None
    deadline: Optional[str] = None

    # Weekly hours
    weekly_match = re.search(
        r"\b(\d+(?:\.\d+)?)\s*hours?\s+"
        r"(?:a|per)\s+week\b",
        normalized,
    )

    if weekly_match:
        available_hours_per_week = float(
            weekly_match.group(1)
        )

    # Daily hours
    daily_hours_match = re.search(
        r"\b(\d+(?:\.\d+)?)\s*hours?\s+"
        r"(?:a|per)\s+day\b",
        normalized,
    )

    if daily_hours_match:
        available_hours_per_week = (
            float(daily_hours_match.group(1))
            * 7
        )

    # Daily minutes
    daily_minutes_match = re.search(
        r"\b(\d+)\s*minutes?\s+"
        r"(?:a|per)\s+day\b",
        normalized,
    )

    if daily_minutes_match:
        available_hours_per_week = (
            float(daily_minutes_match.group(1))
            / 60
            * 7
        )

    # Deadline
    deadline_match = re.search(
        r"\b(?:by|before)\s+"
        r"([a-z]+\s+\d{4}|[a-z]+\b)",
        normalized,
    )

    if deadline_match:
        deadline = deadline_match.group(1).strip()

    confidence = 0.0

    if available_hours_per_week is not None:
        confidence = max(confidence, 0.90)

    if deadline is not None:
        confidence = max(confidence, 0.80)

    return ConstraintContext(
        available_hours_per_week=available_hours_per_week,
        deadline=deadline,
        device_constraints=[],
        language=None,
        confidence=confidence,
    )


# ============================================================================
# UNCERTAINTY DETECTION
# ============================================================================

def detect_uncertainties(
    text: str,
    goal: GoalContext,
    skills: list[SkillMention],
) -> list[Uncertainty]:
    """
    Detect information requiring clarification or verification.

    Uncertainty does NOT mean the learner is wrong.

    It means the Conversation Layer does not have sufficient evidence
    to safely treat the statement as completely verified.
    """

    normalized = normalize_text(text)

    uncertainties: list[Uncertainty] = []

    # Broad AI goal
    generic_ai_goal = re.search(
        r"\bi want to (learn|get into|work in)\s+ai\b",
        normalized,
    )

    if generic_ai_goal:

        specific_role_present = any(
            phrase in normalized
            for phrase in (
                "ai engineer",
                "machine learning engineer",
                "ml engineer",
                "data scientist",
                "generative ai developer",
                "ai researcher",
            )
        )

        if not specific_role_present:

            uncertainties.append(
                Uncertainty(
                    field="goal",
                    reason=(
                        "The term 'AI' is broad and does not "
                        "identify a specific target role."
                    ),
                    possible_values=[
                        "AI Engineer",
                        "Machine Learning Engineer",
                        "Data Scientist",
                        "Generative AI Developer",
                        "AI Researcher",
                    ],
                )
            )

    # Skill without level
    for skill in skills:

        if skill.mentioned_level is None:

            uncertainties.append(
                Uncertainty(
                    field=f"skill:{skill.name}",
                    reason=(
                        "The learner mentioned this skill but "
                        "did not state a clear proficiency level."
                    ),
                    possible_values=[
                        "basic",
                        "intermediate",
                        "strong",
                        "advanced",
                    ],
                )
            )

    # Conflicting Python statements
    advanced_python = bool(
        re.search(
            r"\b(?:advanced|expert|strong)\b"
            r".{0,30}\bpython\b",
            normalized,
        )
    )

    weak_python = bool(
        re.search(
            r"\b(?:basic|beginner|weak|struggle|struggling)\b"
            r".{0,30}\bpython\b",
            normalized,
        )
    )

    if advanced_python and weak_python:

        uncertainties.append(
            Uncertainty(
                field="skill:Python",
                reason=(
                    "The learner provided conflicting "
                    "descriptions of Python ability."
                ),
                possible_values=[
                    "verify with diagnostic assessment",
                ],
            )
        )

    # Career goal without timeline
    if goal.normalized_goal:

        career_terms = (
            "engineer",
            "scientist",
            "developer",
            "analyst",
            "architect",
        )

        is_career_goal = any(
            term in goal.normalized_goal.lower()
            for term in career_terms
        )

        if (
            is_career_goal
            and goal.timeline_months is None
        ):

            uncertainties.append(
                Uncertainty(
                    field="goal.timeline",
                    reason=(
                        "The learner specified a career goal "
                        "but no timeline."
                    ),
                    possible_values=[
                        "ask for target timeline",
                    ],
                )
            )

    return uncertainties


# ============================================================================
# FULL INFORMATION EXTRACTION
# ============================================================================

def extract_information(
    text: str,
    conversation_id: str = "pending",
    learner_id: str = "unknown",
    intent_type: str = "unknown",
    intent_confidence: float = 0.0,
) -> ConversationContext:
    """
    Convert one learner message into a validated ConversationContext.
    """

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    if not text.strip():
        raise ValueError("text cannot be empty")

    goal = extract_goal(text)

    skills = _extract_skill_mentions(text)

    experience = extract_experience(text)

    preferences = extract_preferences(text)

    constraints = extract_constraints(text)

    uncertainties = detect_uncertainties(
        text=text,
        goal=goal,
        skills=skills,
    )

    return ConversationContext(
        conversation_id=conversation_id,
        learner_id=learner_id,
        raw_user_message=text,

        intent=Intent(
            type=intent_type,
            confidence=intent_confidence,
        ),

        goal=(
            goal
            if goal.confidence > 0
            else None
        ),

        skills=skills,

        experience=(
            experience
            if experience.confidence > 0
            else None
        ),

        preferences=(
            preferences
            if preferences.confidence > 0
            else None
        ),

        constraints=(
            constraints
            if constraints.confidence > 0
            else None
        ),

        feedback=[],

        uncertainties=uncertainties,

        clarification_required=bool(
            uncertainties
        ),
    )