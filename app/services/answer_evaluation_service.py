from app.schemas.answer import (
    AnswerEvaluation,
    EvaluationLevel,
)
from app.schemas.diagnostic import DiagnosticQuestion


class AnswerEvaluationService:

    def evaluate(
        self,
        question: DiagnosticQuestion,
        learner_id: str,
        answer: str,
    ) -> AnswerEvaluation:

        cleaned_answer = answer.strip()

        # ----------------------------------------
        # EMPTY ANSWER
        # ----------------------------------------

        if not cleaned_answer:

            return AnswerEvaluation(
                question_id=question.question_id,
                learner_id=learner_id,
                skill_id=question.skill_id,
                correctness=0.0,
                reasoning_quality=0.0,
                concepts_demonstrated=[],
                misconceptions=[],
                evaluation_level=EvaluationLevel.INCORRECT,
                confidence=0.95,
                evidence_score=0.0,
                explanation=(
                    "No answer was provided, so the "
                    "response cannot provide evidence "
                    "of the skill."
                ),
            )

        # ----------------------------------------
        # BASIC LOCAL EVALUATION
        # ----------------------------------------

        answer_length = len(cleaned_answer)

        # Longer answers provide more opportunity
        # to demonstrate reasoning, but length alone
        # must never imply correctness.

        if answer_length < 20:
            correctness = 0.25
            reasoning_quality = 0.15

        elif answer_length < 80:
            correctness = 0.50
            reasoning_quality = 0.40

        elif answer_length < 180:
            correctness = 0.70
            reasoning_quality = 0.65

        else:
            correctness = 0.80
            reasoning_quality = 0.75

        # ----------------------------------------
        # CONCEPT DETECTION
        # ----------------------------------------

        concepts = self._detect_concepts(
            question,
            cleaned_answer,
        )

        # Evidence should be stronger when the learner
        # actually demonstrates concepts related to
        # the question.

        concept_bonus = min(
            len(concepts) * 0.05,
            0.20,
        )

        correctness = min(
            correctness + concept_bonus,
            1.0,
        )

        # ----------------------------------------
        # MISCONCEPTION DETECTION
        # ----------------------------------------

        misconceptions = (
            self._detect_misconceptions(
                question,
                cleaned_answer,
            )
        )

        if misconceptions:
            correctness = max(
                correctness - 0.20,
                0.0,
            )

        # ----------------------------------------
        # EVALUATION LEVEL
        # ----------------------------------------

        level = self._get_level(
            correctness
        )

        # ----------------------------------------
        # EVALUATOR CONFIDENCE
        # ----------------------------------------

        confidence = self._calculate_confidence(
            answer_length=answer_length,
            concept_count=len(concepts),
        )

        # ----------------------------------------
        # EVIDENCE SCORE
        # ----------------------------------------

        evidence_score = (
            0.60 * correctness
            + 0.25 * reasoning_quality
            + 0.15 * confidence
        )

        evidence_score = round(
            min(evidence_score, 1.0),
            4,
        )

        # ----------------------------------------
        # EXPLANATION
        # ----------------------------------------

        explanation = self._build_explanation(
            level=level,
            concepts=concepts,
            misconceptions=misconceptions,
        )

        return AnswerEvaluation(
            question_id=question.question_id,
            learner_id=learner_id,
            skill_id=question.skill_id,
            correctness=round(
                correctness,
                4,
            ),
            reasoning_quality=round(
                reasoning_quality,
                4,
            ),
            concepts_demonstrated=concepts,
            misconceptions=misconceptions,
            evaluation_level=level,
            confidence=round(
                confidence,
                4,
            ),
            evidence_score=evidence_score,
            explanation=explanation,
        )

    # ==================================================
    # CONCEPT DETECTION
    # ==================================================

    @staticmethod
    def _detect_concepts(
        question: DiagnosticQuestion,
        answer: str,
    ) -> list[str]:

        text = answer.lower()

        detected = []

        # ----------------------------------------
        # Python concepts
        # ----------------------------------------

        if question.skill_id == "python":

            concepts = {
                "dictionary": [
                    "dictionary",
                    "dict",
                    "{}",
                    "key",
                    "value",
                ],
                "iteration": [
                    "loop",
                    "iterate",
                    "iteration",
                    "for",
                    "while",
                ],
                "function": [
                    "function",
                    "def",
                    "return",
                ],
                "list": [
                    "list",
                    "array",
                ],
            }

            for concept, keywords in concepts.items():

                if any(
                    keyword in text
                    for keyword in keywords
                ):
                    detected.append(
                        concept
                    )

        # ----------------------------------------
        # SQL concepts
        # ----------------------------------------

        elif question.skill_id == "sql":

            concepts = {
                "where": [
                    "where",
                ],
                "having": [
                    "having",
                ],
                "group_by": [
                    "group by",
                ],
                "aggregate": [
                    "count",
                    "sum",
                    "avg",
                    "max",
                    "min",
                ],
                "subquery": [
                    "subquery",
                    "select",
                ],
            }

            for concept, keywords in concepts.items():

                if any(
                    keyword in text
                    for keyword in keywords
                ):
                    detected.append(
                        concept
                    )

        return detected

    # ==================================================
    # MISCONCEPTION DETECTION
    # ==================================================

    @staticmethod
    def _detect_misconceptions(
        question: DiagnosticQuestion,
        answer: str,
    ) -> list[str]:

        text = answer.lower()

        misconceptions = []

        # ----------------------------------------
        # SQL
        # ----------------------------------------

        if question.skill_id == "sql":

            if (
                "where filters groups"
                in text
            ):
                misconceptions.append(
                    "Confuses WHERE with HAVING."
                )

            if (
                "having filters rows"
                in text
            ):
                misconceptions.append(
                    "Confuses HAVING with WHERE."
                )

        # ----------------------------------------
        # Python
        # ----------------------------------------

        if question.skill_id == "python":

            if (
                "tuple can be changed"
                in text
                or "tuple is mutable"
                in text
            ):
                misconceptions.append(
                    "Incorrectly treats tuples as mutable."
                )

        return misconceptions

    # ==================================================
    # EVALUATION LEVEL
    # ==================================================

    @staticmethod
    def _get_level(
        correctness: float,
    ) -> EvaluationLevel:

        if correctness < 0.35:
            return EvaluationLevel.INCORRECT

        if correctness < 0.60:
            return EvaluationLevel.PARTIAL

        if correctness < 0.80:
            return EvaluationLevel.CORRECT

        return EvaluationLevel.STRONG

    # ==================================================
    # CONFIDENCE
    # ==================================================

    @staticmethod
    def _calculate_confidence(
        answer_length: int,
        concept_count: int,
    ) -> float:

        confidence = 0.50

        if answer_length >= 80:
            confidence += 0.15

        if answer_length >= 180:
            confidence += 0.10

        confidence += min(
            concept_count * 0.05,
            0.20,
        )

        return min(
            confidence,
            1.0,
        )

    # ==================================================
    # EXPLANATION
    # ==================================================

    @staticmethod
    def _build_explanation(
        level: EvaluationLevel,
        concepts: list[str],
        misconceptions: list[str],
    ) -> str:

        if level == EvaluationLevel.INCORRECT:
            explanation = (
                "The answer provides limited evidence "
                "of the required skill."
            )

        elif level == EvaluationLevel.PARTIAL:
            explanation = (
                "The answer demonstrates partial "
                "understanding of the skill."
            )

        elif level == EvaluationLevel.CORRECT:
            explanation = (
                "The answer demonstrates a good "
                "understanding of the skill."
            )

        else:
            explanation = (
                "The answer demonstrates strong "
                "understanding of the skill."
            )

        if concepts:
            explanation += (
                " Concepts demonstrated: "
                + ", ".join(concepts)
                + "."
            )

        if misconceptions:
            explanation += (
                " Potential misconception detected: "
                + " ".join(misconceptions)
            )

        return explanation