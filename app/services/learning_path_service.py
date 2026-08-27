from app.schemas.skill import SkillState
from app.schemas.uncertainty import SkillUncertainty
from app.schemas.learning_path import (
    LearningPath,
    LearningPathItem,
)

from app.domain.skill_dependencies import (
    SKILL_DEPENDENCIES,
)


class LearningPathService:
    """
    Generates a personalized learning path from
    the learner's current intelligence state.
    """

    # ==================================================
    # BUILD LEARNING PATH
    # ==================================================

    def build_path(
        self,
        learner_id: str,
        skill_states: list[SkillState],
        uncertainties: list[SkillUncertainty],
    ) -> LearningPath:

        if not skill_states:
            return LearningPath(
                learner_id=learner_id,
                items=[],
                total_estimated_time_minutes=0,
                explanation=(
                    "No skill intelligence is available "
                    "to generate a personalized learning path."
                ),
            )

        uncertainty_map = {
            uncertainty.skill_id: uncertainty
            for uncertainty in uncertainties
        }

        items = []

        for skill_state in skill_states:

            uncertainty = uncertainty_map.get(
                skill_state.skill_id
            )

            priority = self._calculate_priority(
                skill_state=skill_state,
                uncertainty=uncertainty,
            )

            # A highly mastered and sufficiently
            # confident skill does not need immediate
            # learning-path attention.

            if (
                skill_state.mastery >= 0.85
                and skill_state.confidence >= 0.70
                and (
                    uncertainty is None
                    or uncertainty.uncertainty <= 0.30
                )
            ):
                continue

            items.append(
                LearningPathItem(
                    skill_id=skill_state.skill_id,
                    skill_name=skill_state.skill_name,
                    priority=round(
                        priority,
                        4,
                    ),
                    reason=self._build_reason(
                        skill_state=skill_state,
                        uncertainty=uncertainty,
                    ),
                    estimated_time_minutes=(
                        self._estimate_learning_time(
                            skill_state
                        )
                    ),
                    prerequisites=(
                        self._get_prerequisites(
                            skill_state.skill_id
                        )
                    ),
                )
            )

        # --------------------------------------------------
        # Order the path using both priority and
        # prerequisite relationships.
        # --------------------------------------------------

        items = self._order_by_dependencies(items)

        total_time = sum(
            item.estimated_time_minutes
            for item in items
        )

        return LearningPath(
            learner_id=learner_id,
            items=items,
            total_estimated_time_minutes=total_time,
            explanation=self._build_path_explanation(
                items
            ),
        )

    # ==================================================
    # PREREQUISITES
    # ==================================================

    @staticmethod
    def _get_prerequisites(
        skill_id: str,
    ) -> list[str]:

        return list(
            SKILL_DEPENDENCIES.get(
                skill_id,
                [],
            )
        )

    # ==================================================
    # DEPENDENCY-AWARE ORDERING
    # ==================================================

    @staticmethod
    def _order_by_dependencies(
        items: list[LearningPathItem],
    ) -> list[LearningPathItem]:

        if len(items) <= 1:
            return items

        item_map = {
            item.skill_id: item
            for item in items
        }

        ordered: list[LearningPathItem] = []
        visited: set[str] = set()
        visiting: set[str] = set()

        # --------------------------------------------------
        # Visit prerequisites before the skill itself.
        #
        # Only prerequisites that are already present in
        # the recommended learning path are reordered.
        # We do not automatically create new learning items.
        # --------------------------------------------------

        def visit(
            skill_id: str,
        ) -> None:

            if skill_id in visited:
                return

            # Protect against accidental circular
            # dependency definitions.

            if skill_id in visiting:
                return

            item = item_map.get(skill_id)

            if item is None:
                return

            visiting.add(skill_id)

            for prerequisite in item.prerequisites:

                if prerequisite in item_map:
                    visit(prerequisite)

            visiting.remove(skill_id)
            visited.add(skill_id)
            ordered.append(item)

        # Start with the highest-priority skills.
        # Their prerequisites will be inserted first
        # when those prerequisites are also recommended.

        priority_order = sorted(
            items,
            key=lambda item: item.priority,
            reverse=True,
        )

        for item in priority_order:
            visit(item.skill_id)

        return ordered

    # ==================================================
    # PRIORITY
    # ==================================================

    @staticmethod
    def _calculate_priority(
        skill_state: SkillState,
        uncertainty: SkillUncertainty | None,
    ) -> float:

        mastery_gap = 1.0 - skill_state.mastery

        confidence_gap = 1.0 - skill_state.confidence

        if uncertainty is not None:
            uncertainty_value = uncertainty.uncertainty
        else:
            uncertainty_value = 0.5

        priority = (
            0.50 * mastery_gap
            + 0.25 * confidence_gap
            + 0.25 * uncertainty_value
        )

        return max(
            0.0,
            min(
                1.0,
                priority,
            ),
        )

    # ==================================================
    # LEARNING TIME
    # ==================================================

    @staticmethod
    def _estimate_learning_time(
        skill_state: SkillState,
    ) -> int:

        # Lower mastery means more learning time.

        mastery_gap = 1.0 - skill_state.mastery

        base_time = 30

        estimated_time = (
            base_time
            + round(
                mastery_gap * 60
            )
        )

        return max(
            15,
            estimated_time,
        )

    # ==================================================
    # ITEM REASON
    # ==================================================

    @staticmethod
    def _build_reason(
        skill_state: SkillState,
        uncertainty: SkillUncertainty | None,
    ) -> str:

        reasons = []

        if skill_state.mastery < 0.50:
            reasons.append(
                "your current mastery of this skill is low"
            )

        elif skill_state.mastery < 0.75:
            reasons.append(
                "your current mastery of this skill "
                "still has room for improvement"
            )

        if skill_state.confidence < 0.60:
            reasons.append(
                "there is limited confidence in the "
                "current skill estimate"
            )

        if (
            uncertainty is not None
            and uncertainty.uncertainty >= 0.50
        ):
            reasons.append(
                "the skill has significant uncertainty"
            )

        if not reasons:
            reasons.append(
                "the skill can be strengthened further"
            )

        if len(reasons) == 1:
            reason_text = reasons[0]

        elif len(reasons) == 2:
            reason_text = (
                f"{reasons[0]} and {reasons[1]}"
            )

        else:
            reason_text = (
                ", ".join(reasons[:-1])
                + ", and "
                + reasons[-1]
            )

        return (
            f"This skill is recommended because "
            f"{reason_text}."
        )

    # ==================================================
    # PATH EXPLANATION
    # ==================================================

    @staticmethod
    def _build_path_explanation(
        items: list[LearningPathItem],
    ) -> str:

        if not items:
            return (
                "Current learner evidence indicates "
                "that no immediate learning intervention "
                "is required."
            )

        if len(items) == 1:
            return (
                "The learning path focuses on the "
                "highest-priority skill based on the "
                "learner's current mastery, confidence, "
                "and uncertainty."
            )

        return (
            "The learning path prioritizes skills with "
            "the largest mastery gaps, lower confidence, "
            "and greater uncertainty while respecting "
            "their prerequisite relationships."
        )