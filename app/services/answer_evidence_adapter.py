from datetime import datetime, timezone

from app.schemas.answer import AnswerEvaluation
from app.schemas.evidence import Evidence, EvidenceType


class AnswerEvidenceAdapter:

    def convert(
        self,
        evaluation: AnswerEvaluation,
    ) -> Evidence:

        return Evidence(
            evidence_id=self._generate_evidence_id(
                evaluation
            ),
            learner_id=evaluation.learner_id,
            skill_id=evaluation.skill_id,
            evidence_type=EvidenceType.DIAGNOSTIC,
            score=evaluation.evidence_score,
            reliability=self._calculate_reliability(
                evaluation
            ),
            source_reference=evaluation.question_id,

            # Evidence must record when it was generated.
            timestamp=datetime.now(timezone.utc),

            metadata={
                "correctness": evaluation.correctness,
                "reasoning_quality": (
                    evaluation.reasoning_quality
                ),
                "concepts_demonstrated": (
                    evaluation.concepts_demonstrated
                ),
                "misconceptions": (
                    evaluation.misconceptions
                ),
                "evaluation_level": (
                    evaluation.evaluation_level.value
                ),
                "evaluation_confidence": (
                    evaluation.confidence
                ),
                "explanation": evaluation.explanation,
            },
        )

    # ==================================================
    # EVIDENCE ID
    # ==================================================

    @staticmethod
    def _generate_evidence_id(
        evaluation: AnswerEvaluation,
    ) -> str:

        return (
            f"diag_"
            f"{evaluation.learner_id}_"
            f"{evaluation.question_id}"
        )

    # ==================================================
    # RELIABILITY
    # ==================================================

    @staticmethod
    def _calculate_reliability(
        evaluation: AnswerEvaluation,
    ) -> float:

        base_reliability = 0.75

        reliability = (
            base_reliability
            * evaluation.confidence
        )

        return round(
            min(
                max(
                    reliability,
                    0.0,
                ),
                1.0,
            ),
            4,
        )