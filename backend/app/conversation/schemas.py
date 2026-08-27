from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# ============================================================
# ENUM-LIKE CONSTANTS
# ============================================================

INTENT_TYPES = {
    "goal_definition",
    "skill_update",
    "progress_query",
    "recommendation_query",
    "recommendation_explanation",
    "challenge_recommendation",
    "goal_change",
    "schedule_change",
    "preference_update",
    "feedback",
    "assessment_request",
    "concept_question",
    "general_learning_query",
    "clarification_response",
    "unknown",
}


# ============================================================
# CORE CONVERSATION MODELS
# ============================================================

class Intent(BaseModel):
    """
    Represents what the learner is trying to accomplish
    in the current conversation turn.
    """

    type: str
    confidence: float = Field(ge=0.0, le=1.0)


class SkillMention(BaseModel):
    """
    A skill mentioned by the learner.

    IMPORTANT:
    This represents a conversational/self-reported claim.
    It does NOT represent verified competency.
    """

    name: str
    mentioned_level: Optional[str] = None

    # Where this information came from.
    # Example: self_report, conversation
    source: str = "conversation"

    # Confidence that the conversation layer correctly
    # understood the learner's statement.
    confidence: float = Field(ge=0.0, le=1.0)


class GoalContext(BaseModel):
    """
    Goal information extracted from the conversation.
    """

    raw_text: Optional[str] = None
    normalized_goal: Optional[str] = None
    target_role: Optional[str] = None

    timeline_months: Optional[int] = Field(
        default=None,
        ge=1,
        le=120,
    )

    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
    )


class ExperienceContext(BaseModel):
    """
    Learner experience information mentioned in conversation.
    """

    education: Optional[str] = None
    year_of_study: Optional[int] = Field(
        default=None,
        ge=1,
        le=10,
    )

    experience_level: Optional[str] = None
    years_of_experience: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=80.0,
    )

    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
    )


class PreferenceContext(BaseModel):
    """
    Learning preferences mentioned by the learner.
    """

    learning_style: Optional[str] = None

    preferred_content_types: List[str] = Field(
        default_factory=list
    )

    avoided_content_types: List[str] = Field(
        default_factory=list
    )

    preferred_session_minutes: Optional[int] = Field(
        default=None,
        ge=5,
        le=600,
    )

    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
    )


class ConstraintContext(BaseModel):
    """
    Practical learner constraints.
    """

    available_hours_per_week: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=168.0,
    )

    deadline: Optional[str] = None

    device_constraints: List[str] = Field(
        default_factory=list
    )

    language: Optional[str] = None

    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
    )


class FeedbackContext(BaseModel):
    """
    Feedback explicitly provided by the learner.
    """

    category: str
    value: str
    target: Optional[str] = None
    reason: Optional[str] = None

    confidence: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
    )


class Uncertainty(BaseModel):
    """
    Something the conversation layer could not reliably determine.
    """

    field: str
    reason: str

    possible_values: List[str] = Field(
        default_factory=list
    )


# ============================================================
# CONVERSATION CONTEXT
# ============================================================

class ConversationContext(BaseModel):
    """
    MAIN CONTRACT between the Conversation Layer
    and the Learner Intelligence Layer.

    This object contains information discovered from
    the learner's conversation.

    It must NOT contain unverified final competency scores.
    """

    conversation_id: str
    learner_id: str

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    intent: Intent

    goal: Optional[GoalContext] = None

    skills: List[SkillMention] = Field(
        default_factory=list
    )

    experience: Optional[ExperienceContext] = None

    preferences: Optional[PreferenceContext] = None

    constraints: Optional[ConstraintContext] = None

    feedback: List[FeedbackContext] = Field(
        default_factory=list
    )

    uncertainties: List[Uncertainty] = Field(
        default_factory=list
    )

    clarification_required: bool = False

    # Original user message for traceability.
    raw_user_message: Optional[str] = None


# ============================================================
# INTELLIGENCE → CONVERSATION
# ============================================================

class ResponseContext(BaseModel):
    """
    Structured information returned by the intelligence
    layer to help the Conversation Layer generate a response.
    """

    decision_type: Optional[str] = None

    recommendation: Optional[str] = None

    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
    )

    reasons: List[str] = Field(
        default_factory=list
    )

    facts: Dict[str, Any] = Field(
        default_factory=dict
    )

    requires_user_confirmation: bool = False


# ============================================================
# USER-FACING RESPONSE
# ============================================================

class UIAction(BaseModel):
    """
    Optional action that the frontend can render as a button
    or interactive control.
    """

    label: str
    action: str
    payload: Dict[str, Any] = Field(
        default_factory=dict
    )


class AssistantResponse(BaseModel):
    """
    Final user-facing response.

    Used by:
        Chat
        Voice
        Avatar
        Frontend UI
    """

    response_id: str

    text: str

    intent: Optional[str] = None

    emotion: Optional[str] = None

    action: Optional[str] = None

    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
    )

    ui_actions: List[UIAction] = Field(
        default_factory=list
    )