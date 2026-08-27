"""
Deterministic intent detection for the Aether Conversation Layer.

This module performs a predictable first-pass classification of
learner messages without calling an external AI/LLM.

Design principle:
    - Clear messages are classified deterministically.
    - Ambiguous messages return a low-confidence result.
    - A future LLM layer can handle low-confidence cases.

This module does NOT determine learner competency.
It only determines what the learner is trying to communicate.
"""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class IntentResult:
    """
    Result produced by the deterministic intent detector.

    Attributes:
        intent:
            Detected intent name.

        confidence:
            Heuristic confidence score between 0 and 1.
            This is NOT a calibrated probability.

        matched_patterns:
            Patterns that matched the current message.
            Useful for debugging and explainability.
    """

    intent: str
    confidence: float
    matched_patterns: tuple[str, ...] = ()


# ---------------------------------------------------------------------------
# Intent patterns
# ---------------------------------------------------------------------------
#
# IMPORTANT:
# Order matters.
#
# More specific intents are placed before more general intents so that
# messages such as:
#
#   "Why did you recommend statistics?"
#
# are not confused with generic concept questions.
# ---------------------------------------------------------------------------

INTENT_PATTERNS: dict[str, tuple[str, ...]] = {

    # -----------------------------------------------------------------------
    # 1. GOAL CHANGE
    # -----------------------------------------------------------------------
    "goal_change": (
        r"\b(change|switch|update|replace)\b.*\b(goal|career|target)\b",
        r"\bi changed my goal\b",
        r"\binstead\b.*\bwant to become\b",
        r"\brather\b.*\bwant to become\b",
        r"\bno longer\b.*\bwant to\b",
        r"\bi want a different career\b",
    ),

    # -----------------------------------------------------------------------
    # 2. EXPLICIT RECOMMENDATION CHALLENGE
    # -----------------------------------------------------------------------
    #
    # IMPORTANT:
    # "I already know Python."
    #       -> skill_update
    #
    # "I already know Python, so I don't need this course."
    #       -> challenge_recommendation
    #
    # Therefore, merely saying "I already know..." is NOT enough to
    # classify something as a challenge.
    # -----------------------------------------------------------------------
    "challenge_recommendation": (
        r"\b(i don't need|i do not need)\b.*\b(this|that|it|course|resource|recommendation)\b",
        r"\b(i think|i feel)\b.*\b(don't|do not)\b.*\bneed\b",
        r"\b(this|that)\b.*\b(unnecessary|not necessary)\b",
        r"\b(i think|i feel)\b.*\b(this|that)\b.*\bwrong\b",
        r"\b(i disagree)\b.*\b(recommendation|suggestion|plan)\b",
        r"\b(remove|skip)\b.*\b(this|that|course|topic|resource)\b",
        r"\b(i don't want)\b.*\b(this|that|course|resource)\b",
    ),

    # -----------------------------------------------------------------------
    # 3. RECOMMENDATION EXPLANATION
    # -----------------------------------------------------------------------
    #
    # This means the learner wants to understand WHY something was
    # recommended, rather than rejecting it.
    # -----------------------------------------------------------------------
    "recommendation_explanation": (
        r"\bwhy\b.*\b(recommend|recommended|recommendation)\b",
        r"\bwhy\b.*\b(suggest|suggested|suggestion)\b",
        r"\bwhy\b.*\b(chosen|selected)\b",
        r"\bwhy am i\b.*\b(learning|taking)\b",
        r"\bwhy do i need\b.*\b(course|topic|skill|resource)\b",
        r"\bwhat made you\b.*\b(recommend|suggest)\b",
    ),

    # -----------------------------------------------------------------------
    # 4. SCHEDULE CHANGE
    # -----------------------------------------------------------------------
    "schedule_change": (
        r"\b(can only|only have|have only)\b.*\b(minutes?|hours?)\b",
        r"\b(my|the)\b.*\b(schedule|availability)\b.*\b(change|changed)\b",
        r"\bi can study\b.*\b(minutes?|hours?)\b",
        r"\bi only have\b.*\b(minutes?|hours?)\b",
        r"\bi don't have much time\b",
        r"\bi have less time\b",
        r"\bi have more time\b",
    ),

    # -----------------------------------------------------------------------
    # 5. ASSESSMENT REQUEST
    # -----------------------------------------------------------------------
    "assessment_request": (
        r"\bquiz me\b",
        r"\btest me\b",
        r"\bassess me\b",
        r"\bevaluate me\b",
        r"\btest my\b.*\bknowledge\b",
        r"\btest my\b.*\bskills\b",
        r"\bgive me\b.*\bquiz\b",
        r"\bgive me\b.*\btest\b",
        r"\bcheck my\b.*\bknowledge\b",
    ),

    # -----------------------------------------------------------------------
    # 6. PROGRESS QUERY
    # -----------------------------------------------------------------------
    "progress_query": (
        r"\bhow am i doing\b",
        r"\bshow me\b.*\bprogress\b",
        r"\bmy progress\b",
        r"\bhow far\b.*\bam i\b",
        r"\bwhat have i completed\b",
        r"\bwhere am i\b.*\b(path|journey)\b",
        r"\bhow much\b.*\bcompleted\b",
        r"\bwhat's left\b",
        r"\bwhat is left\b",
    ),

    # -----------------------------------------------------------------------
    # 7. SKILL UPDATE
    # -----------------------------------------------------------------------
    #
    # This represents a learner statement about their current knowledge
    # or previous experience.
    # -----------------------------------------------------------------------
    "skill_update": (
        r"\bi know\b.*\b(python|sql|java|javascript|c\+\+|machine learning|deep learning|statistics)\b",
        r"\bi already know\b.*\b[a-z0-9+# ]+\b",
        r"\bi have experience\b.*\bwith\b",
        r"\bi'm experienced\b.*\bwith\b",
        r"\bi am experienced\b.*\bwith\b",
        r"\bi have worked with\b",
        r"\bi've worked with\b",
        r"\bi've learned\b",
        r"\bi have learned\b",
        r"\bi completed\b.*\b(course|training|module)\b",
    ),

    # -----------------------------------------------------------------------
    # 8. PREFERENCE UPDATE
    # -----------------------------------------------------------------------
    "preference_update": (
        r"\bi prefer\b",
        r"\bi don't like\b",
        r"\bi do not like\b",
        r"\bi like\b.*\b(projects?|videos?|reading|practice)\b",
        r"\bprefer\b.*\b(projects?|videos?|reading|hands[- ]on|practice)\b",
        r"\bi learn better\b.*\bthrough\b",
    ),

    # -----------------------------------------------------------------------
    # 9. GENERAL FEEDBACK
    # -----------------------------------------------------------------------
    "feedback": (
        r"\btoo easy\b",
        r"\btoo hard\b",
        r"\btoo difficult\b",
        r"\btoo long\b",
        r"\btoo short\b",
        r"\bnot useful\b",
        r"\bnot helpful\b",
        r"\bvery helpful\b",
        r"\bvery useful\b",
        r"\bi liked\b.*\b(course|resource|lesson)\b",
        r"\bi didn't like\b.*\b(course|resource|lesson)\b",
    ),

    # -----------------------------------------------------------------------
    # 10. GOAL DEFINITION
    # -----------------------------------------------------------------------
    "goal_definition": (
        r"\bi want to become\b",
        r"\bi want to be\b",
        r"\bi want to learn\b",
        r"\bmy goal is\b",
        r"\bi'm aiming for\b",
        r"\bi am aiming for\b",
        r"\bi'd like to become\b",
        r"\bi would like to become\b",
        r"\bi want a career in\b",
    ),

    # -----------------------------------------------------------------------
    # 11. GENERAL CONCEPT QUESTION
    # -----------------------------------------------------------------------
    #
    # Keep recommendation-specific "why" patterns above this section.
    #
    # Examples:
    #   "Why is gradient descent useful?"
    #       -> concept_question
    #
    #   "Why did you recommend statistics?"
    #       -> recommendation_explanation
    # -----------------------------------------------------------------------
    "concept_question": (
        r"^\s*what\b",
        r"^\s*why\b",
        r"^\s*how\b",
        r"^\s*when\b",
        r"^\s*where\b",
        r"^\s*which\b",
        r"\bexplain\b",
        r"\bwhat does\b",
        r"\bwhy does\b",
        r"\bwhy is\b",
        r"\bhow does\b",
        r"\bhow do\b",
    ),
}


def normalize_text(text: str) -> str:
    """
    Normalize user input before classification.

    Operations:
        1. Remove leading/trailing whitespace.
        2. Convert to lowercase.
        3. Collapse repeated whitespace.

    Args:
        text: Raw user message.

    Returns:
        Normalized message.
    """

    if not isinstance(text, str):
        raise TypeError("text must be a string")

    text = text.strip().lower()
    text = re.sub(r"\s+", " ", text)

    return text


def detect_intent(text: str) -> IntentResult:
    """
    Detect the most likely learner intent deterministically.

    The classifier checks known patterns in priority order.

    If nothing reliable matches, UNKNOWN is returned with low confidence.
    This allows a future LLM semantic fallback to handle the message.

    Args:
        text: Raw learner message.

    Returns:
        IntentResult containing:
            - intent
            - confidence
            - matched_patterns
    """

    normalized = normalize_text(text)

    # Empty input is explicitly handled.
    if not normalized:
        return IntentResult(
            intent="unknown",
            confidence=0.0,
        )

    # Check intent patterns in priority order.
    for intent, patterns in INTENT_PATTERNS.items():

        matches = tuple(
            pattern
            for pattern in patterns
            if re.search(pattern, normalized)
        )

        if matches:

            # This is a heuristic score.
            # It should NOT be interpreted as a calibrated probability.
            confidence = 0.90 if len(matches) >= 2 else 0.82

            return IntentResult(
                intent=intent,
                confidence=confidence,
                matched_patterns=matches,
            )

    # Nothing matched with sufficient deterministic evidence.
    return IntentResult(
        intent="unknown",
        confidence=0.25,
    )