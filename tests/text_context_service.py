from datetime import datetime

from app.schemas.conversation import ConversationContext
from app.services.context_service import ContextIngestionService


def test_context_ingestion():

    context = ConversationContext(
        conversation_id="conv_00124",
        learner_id="user_001",
        timestamp=datetime.now(),

        intent={
            "type": "goal_definition",
            "confidence": 0.96
        },

        goal={
            "raw_text": "I want to become an AI Engineer",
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
            "content_preference": ["projects"],
            "confidence": 0.78
        },

        constraints={
            "available_hours_per_week": 8,
            "deadline": None,
            "confidence": 0.73
        }
    )

    service = ContextIngestionService()

    learner_state, evidence = service.process(context)

    assert learner_state.learner_id == "user_001"

    assert len(learner_state.skills) == 2

    assert learner_state.skills[0].skill_id == "python"

    assert learner_state.skills[0].mastery == 0.75

    assert learner_state.skills[0].status == "unverified"

    assert len(evidence) == 2

    assert evidence[0].evidence_type.value == "self_report"