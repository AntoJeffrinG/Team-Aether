from backend.app.conversation.schemas import (
    ConversationContext,
    GoalContext,
    Intent,
    SkillMention,
)


def test_conversation_context_creation():
    context = ConversationContext(
        conversation_id="conv_001",
        learner_id="user_001",
        raw_user_message=(
            "I want to become an AI Engineer in six months."
        ),
        intent=Intent(
            type="goal_definition",
            confidence=0.97,
        ),
        goal=GoalContext(
            raw_text=(
                "I want to become an AI Engineer in six months."
            ),
            normalized_goal="AI Engineer",
            target_role="AI Engineer",
            timeline_months=6,
            confidence=0.94,
        ),
        skills=[
            SkillMention(
                name="Python",
                mentioned_level="strong",
                source="self_report",
                confidence=0.90,
            )
        ],
    )

    assert context.learner_id == "user_001"
    assert context.intent.type == "goal_definition"
    assert context.goal.normalized_goal == "AI Engineer"
    assert context.skills[0].name == "Python"


def test_invalid_confidence_is_rejected():
    try:
        Intent(
            type="goal_definition",
            confidence=1.5,
        )
        assert False, "Expected validation error"
    except ValueError:
        pass