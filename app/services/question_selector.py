from app.schemas.diagnostic import (
    DiagnosticQuestion,
    QuestionScore,
)
from app.schemas.skill import SkillState
from app.schemas.uncertainty import SkillUncertainty


class QuestionSelector:

    def score_question(
        self,
        question: DiagnosticQuestion,
        skill_state: SkillState,
        uncertainty: SkillUncertainty,
        goal_skills: list[str],
    ) -> QuestionScore:

        # ----------------------------------------
        # 1. GOAL RELEVANCE
        # ----------------------------------------

        if question.skill_id in goal_skills:
            goal_relevance = 1.0
        else:
            goal_relevance = 0.2

        # ----------------------------------------
        # 2. UNCERTAINTY RELEVANCE
        # ----------------------------------------

        uncertainty_relevance = uncertainty.uncertainty

        # ----------------------------------------
        # 3. EXPECTED INFORMATION GAIN
        # ----------------------------------------

        information_gain = (
            question.expected_information_gain
        )

        # ----------------------------------------
        # 4. DIFFICULTY FIT
        # ----------------------------------------

        difficulty_fit = self._difficulty_fit(
            question.difficulty,
            skill_state.mastery,
        )

        # ----------------------------------------
        # 5. PREREQUISITE VALUE
        # ----------------------------------------

        prerequisite_value = (
            self._prerequisite_value(
                question,
                skill_state,
            )
        )

        # ----------------------------------------
        # 6. LEARNER BURDEN
        # ----------------------------------------

        burden_penalty = min(
            question.estimated_time_minutes / 10,
            1.0,
        )

        # ----------------------------------------
        # 7. FINAL QUESTION SCORE
        # ----------------------------------------

        score = (
            0.20 * goal_relevance
            + 0.25 * uncertainty_relevance
            + 0.30 * information_gain
            + 0.15 * difficulty_fit
            + 0.10 * prerequisite_value
            - 0.10 * burden_penalty
        )

        return QuestionScore(
            question_id=question.question_id,
            score=round(score, 4),

            goal_relevance=round(
                goal_relevance,
                4,
            ),

            uncertainty_relevance=round(
                uncertainty_relevance,
                4,
            ),

            information_gain=round(
                information_gain,
                4,
            ),

            difficulty_fit=round(
                difficulty_fit,
                4,
            ),

            prerequisite_value=round(
                prerequisite_value,
                4,
            ),

            burden_penalty=round(
                burden_penalty,
                4,
            ),
        )

    # ==================================================
    # SELECT BEST QUESTION
    # ==================================================

    def select_best(
        self,
        questions: list[DiagnosticQuestion],
        skill_state: SkillState,
        uncertainty: SkillUncertainty,
        goal_skills: list[str],
    ) -> tuple[DiagnosticQuestion, QuestionScore]:

        # Only consider questions related to
        # the learner's current skill.

        candidates = [
            question
            for question in questions
            if question.skill_id == skill_state.skill_id
        ]

        if not candidates:
            raise ValueError(
                f"No diagnostic questions found "
                f"for skill: {skill_state.skill_id}"
            )

        # Score every candidate question.

        scored_questions = [
            (
                question,
                self.score_question(
                    question=question,
                    skill_state=skill_state,
                    uncertainty=uncertainty,
                    goal_skills=goal_skills,
                ),
            )
            for question in candidates
        ]

        # Select the question with the
        # highest overall intelligence score.

        best_question, best_score = max(
            scored_questions,
            key=lambda item: item[1].score,
        )

        return best_question, best_score

    # ==================================================
    # EXPLAIN QUESTION SELECTION
    # ==================================================

    def explain_selection(
        self,
        question: DiagnosticQuestion,
        score: QuestionScore,
    ) -> str:

        reasons = []

        # ----------------------------------------
        # GOAL RELEVANCE
        # ----------------------------------------

        if score.goal_relevance >= 0.8:
            reasons.append(
                "the skill is directly relevant to your goal"
            )

        # ----------------------------------------
        # UNCERTAINTY
        # ----------------------------------------

        if score.uncertainty_relevance >= 0.6:
            reasons.append(
                "your current ability in this skill "
                "has significant uncertainty"
            )

        # ----------------------------------------
        # INFORMATION GAIN
        # ----------------------------------------

        if score.information_gain >= 0.7:
            reasons.append(
                "the question can provide strong evidence "
                "about your actual ability"
            )

        # ----------------------------------------
        # DIFFICULTY FIT
        # ----------------------------------------

        if score.difficulty_fit >= 0.7:
            reasons.append(
                "the difficulty is well matched "
                "to your current estimated level"
            )

        # ----------------------------------------
        # PREREQUISITE VALUE
        # ----------------------------------------

        if score.prerequisite_value >= 0.7:
            reasons.append(
                "it also helps verify important "
                "prerequisite knowledge"
            )

        # ----------------------------------------
        # FALLBACK
        # ----------------------------------------

        if not reasons:
            reasons.append(
                "it provides useful evidence about "
                "your current skill level"
            )

        # ----------------------------------------
        # BUILD NATURAL EXPLANATION
        # ----------------------------------------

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
            f"I'm asking this because {reason_text}."
        )

    # ==================================================
    # DIFFICULTY FIT
    # ==================================================

    @staticmethod
    def _difficulty_fit(
        difficulty: float,
        mastery: float,
    ) -> float:

        difference = abs(
            difficulty - mastery
        )

        return max(
            0.0,
            1.0 - difference,
        )

    # ==================================================
    # PREREQUISITE VALUE
    # ==================================================

    @staticmethod
    def _prerequisite_value(
        question: DiagnosticQuestion,
        skill_state: SkillState,
    ) -> float:

        # No prerequisites means the question
        # still has some diagnostic value.

        if not question.prerequisite_skills:
            return 0.3

        # If the current skill itself is listed
        # as a prerequisite, verifying it has
        # additional value.

        if skill_state.skill_id in (
            question.prerequisite_skills
        ):
            return 0.8

        return 0.4