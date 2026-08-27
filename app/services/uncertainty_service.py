from app.schemas.evidence import Evidence
from app.schemas.uncertainty import (
    SkillUncertainty,
    UncertaintyLevel,
)


class UncertaintyService:

    OBJECTIVE_EVIDENCE = {
        "diagnostic",
        "assessment",
        "practice",
        "project",
        "certification",
    }

    def calculate(
        self,
        skill_id: str,
        evidence: list[Evidence],
    ) -> SkillUncertainty:

        skill_evidence = [
            item
            for item in evidence
            if item.skill_id == skill_id
        ]

        if not skill_evidence:

            return SkillUncertainty(
                skill_id=skill_id,
                uncertainty=1.0,
                level=UncertaintyLevel.CRITICAL,
                evidence_count=0,
                confidence=0.0,
                verification_gap=1.0,
                diagnostic_needed=True,
            )

        evidence_count = len(skill_evidence)

        evidence_types = {
            item.evidence_type.value
            for item in skill_evidence
        }

        objective_count = sum(
            1
            for item in skill_evidence
            if item.evidence_type.value
            in self.OBJECTIVE_EVIDENCE
        )

        # -----------------------------------------
        # Evidence quantity
        # -----------------------------------------

        quantity_score = min(
            evidence_count / 5,
            1.0,
        )

        # -----------------------------------------
        # Evidence diversity
        # -----------------------------------------

        diversity_score = min(
            len(evidence_types) / 3,
            1.0,
        )

        # -----------------------------------------
        # Objective verification
        # -----------------------------------------

        verification_score = min(
            objective_count / 2,
            1.0,
        )

        # -----------------------------------------
        # Combine evidence quality
        # -----------------------------------------

        certainty = (
            0.25 * quantity_score
            + 0.20 * diversity_score
            + 0.55 * verification_score
        )

        uncertainty = 1 - certainty

        verification_gap = (
            1 - verification_score
        )

        level = self._get_level(
            uncertainty
        )

        diagnostic_needed = (
            uncertainty >= 0.50
        )

        return SkillUncertainty(
            skill_id=skill_id,
            uncertainty=round(
                uncertainty,
                4,
            ),
            level=level,
            evidence_count=evidence_count,
            confidence=round(
                certainty,
                4,
            ),
            verification_gap=round(
                verification_gap,
                4,
            ),
            diagnostic_needed=diagnostic_needed,
        )

    @staticmethod
    def _get_level(
        uncertainty: float,
    ) -> UncertaintyLevel:

        if uncertainty >= 0.75:
            return UncertaintyLevel.CRITICAL

        if uncertainty >= 0.50:
            return UncertaintyLevel.HIGH

        if uncertainty >= 0.25:
            return UncertaintyLevel.MEDIUM

        return UncertaintyLevel.LOW