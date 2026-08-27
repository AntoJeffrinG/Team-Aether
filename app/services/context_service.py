from datetime import datetime
from uuid import uuid4

from app.schemas.conversation import ConversationContext
from app.schemas.evidence import Evidence, EvidenceType
from app.schemas.goal import GoalState
from app.schemas.learner import LearnerProfile, LearnerState
from app.schemas.preference import PreferenceState
from app.schemas.skill import SkillState, SkillStatus


# Temporary prototype mapping.
# We will move this into domain/rules.py later.
LEVEL_TO_SCORE = {
    "beginner": 0.25,
    "basic": 0.40,
    "intermediate": 0.60,
    "strong": 0.75,
    "advanced": 0.90,
    "expert": 0.95,
}


SELF_REPORT_RELIABILITY = 0.30


class ContextIngestionService:

    def process(
        self,
        context: ConversationContext,
    ) -> tuple[LearnerState, list[Evidence]]:

        skills = []
        evidence_records = []

        # -----------------------------------------
        # 1. Process skills
        # -----------------------------------------

        for skill in context.skills:

            normalized_level = (
                skill.mentioned_level.lower()
                if skill.mentioned_level
                else None
            )

            mastery = LEVEL_TO_SCORE.get(
                normalized_level,
                0.0
            )

            skill_id = self._normalize_skill_id(
                skill.name
            )

            evidence = Evidence(
                evidence_id=str(uuid4()),
                learner_id=context.learner_id,
                skill_id=skill_id,
                evidence_type=EvidenceType.SELF_REPORT,
                score=mastery,
                reliability=SELF_REPORT_RELIABILITY,
                source_reference=context.conversation_id,
                timestamp=context.timestamp,
                metadata={
                    "mentioned_level": skill.mentioned_level,
                    "confidence": skill.confidence,
                },
            )

            evidence_records.append(evidence)

            skill_state = SkillState(
                skill_id=skill_id,
                skill_name=skill.name,
                mastery=mastery,
                confidence=skill.confidence,
                status=SkillStatus.UNVERIFIED,
                evidence_count=1,
                last_evaluated=context.timestamp,
            )

            skills.append(skill_state)

        # -----------------------------------------
        # 2. Process goal
        # -----------------------------------------

        goals = []

        if context.goal:

            goal = GoalState(
                goal_id=str(uuid4()),
                target=context.goal.normalized_goal,
                timeline_months=context.goal.timeline_months,
                priority=1,
                confidence=context.goal.confidence,
                status="active",
            )

            goals.append(goal)

        # -----------------------------------------
        # 3. Process profile
        # -----------------------------------------

        profile = LearnerProfile()

        if context.experience:

            profile = LearnerProfile(
                education=context.experience.education,
                experience_level=context.experience.experience_level,
            )

        # -----------------------------------------
        # 4. Process preferences
        # -----------------------------------------

        preferences = []

        if context.preferences:

            if context.preferences.learning_style:

                preferences.append(
                    PreferenceState(
                        preference=context.preferences.learning_style,
                        score=context.preferences.confidence,
                        confidence=context.preferences.confidence,
                        source="self_report",
                    )
                )

            for preference in context.preferences.content_preference:

                preferences.append(
                    PreferenceState(
                        preference=preference,
                        score=context.preferences.confidence,
                        confidence=context.preferences.confidence,
                        source="self_report",
                    )
                )

        # -----------------------------------------
        # 5. Process constraints
        # -----------------------------------------

        constraints = {}

        if context.constraints:

            constraints = {
                "available_hours_per_week":
                    context.constraints.available_hours_per_week,

                "deadline":
                    context.constraints.deadline,
            }

        # -----------------------------------------
        # 6. Determine uncertainties
        # -----------------------------------------

        uncertainties = list(
            context.uncertainties
        )

        for skill in skills:

            if skill.confidence < 0.60:
                uncertainties.append(skill.skill_id)

        # Remove duplicates
        uncertainties = list(
            dict.fromkeys(uncertainties)
        )

        # -----------------------------------------
        # 7. Build LearnerState
        # -----------------------------------------

        learner_state = LearnerState(
            learner_id=context.learner_id,
            version=1,
            updated_at=datetime.now(),
            profile=profile,
            goals=goals,
            skills=skills,
            preferences=preferences,
            constraints=constraints,
            uncertainties=uncertainties,
        )

        return learner_state, evidence_records

    @staticmethod
    def _normalize_skill_id(skill_name: str) -> str:

        return (
            skill_name
            .strip()
            .lower()
            .replace(" ", "_")
        )