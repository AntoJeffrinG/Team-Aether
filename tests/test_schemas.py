from datetime import datetime

from app.schemas.conversation import ConversationContext


def test_conversation_context():

    context = ConversationContext(
        conversation_id="conv_00124",
        learner_id="user_001",
        timestamp=datetime.now(),

        intent={
            "type": "goal_definition",
            "confidence": 0.96
        },

        goal={
            "raw_text": "I want to become an AI Engineer within 6 months",
            "normalized_goal": "AI Engineer",
            "timeline_months": 6,
            "confidence": 0.93
        },

        skills=[
            {
                "name": "Python",
                "mentioned_level": "strong",
                "source": "self_report",
                "confidence": 0.86
            },
            {
                "name": "SQL",
                "mentioned_level": "basic",
                "source": "self_report",
                "confidence": 0.82
            }
        ],

        experience={
            "education": "CSE student",
            "experience_level": "student",
            "confidence": 0.91
        },

        preferences={
            "learning_style": "hands_on",
            "content_preference": [
                "projects",
                "interactive"
            ],
            "confidence": 0.78
        },

        constraints={
            "available_hours_per_week": 8,
            "deadline": None,
            "confidence": 0.73
        }
    )

    assert context.learner_id == "user_001"

    assert context.goal.normalized_goal == "AI Engineer"

    assert len(context.skills) == 2

    assert context.skills[0].name == "Python"