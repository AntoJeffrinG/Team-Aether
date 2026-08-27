from datetime import datetime
from math import exp

from app.domain.rules import EVIDENCE_RELIABILITY
from app.schemas.evidence import (
    Evidence,
    EvidenceContribution,
    EvidenceSummary,
)


class EvidenceService:

    def calculate_contribution(
        self,
        evidence: Evidence,
    ) -> EvidenceContribution:

        if evidence.score is None:

            raw_score = 0.0

        else:

            raw_score = evidence.score

        reliability = (
            EVIDENCE_RELIABILITY[
                evidence.evidence_type
            ]
        )

        contribution = (
            raw_score * reliability
        )

        return EvidenceContribution(
            evidence_id=evidence.evidence_id,
            skill_id=evidence.skill_id,
            raw_score=raw_score,
            reliability=reliability,
            contribution=contribution,
            evidence_type=evidence.evidence_type,
        )

    def summarize(
        self,
        evidence_list: list[Evidence],
        skill_id: str,
    ) -> EvidenceSummary:

        skill_evidence = [
            evidence
            for evidence in evidence_list
            if evidence.skill_id == skill_id
        ]

        if not skill_evidence:

            return EvidenceSummary(
                skill_id=skill_id,
                evidence_count=0,
                weighted_score=0.0,
                confidence=0.0,
            )

        contributions = [
            self.calculate_contribution(evidence)
            for evidence in skill_evidence
        ]

        total_weight = sum(
            item.reliability
            for item in contributions
        )

        if total_weight == 0:

            weighted_score = 0.0

        else:

            weighted_score = (
                sum(
                    item.raw_score * item.reliability
                    for item in contributions
                )
                / total_weight
            )

        confidence = self._calculate_confidence(
            contributions
        )

        strongest = max(
            contributions,
            key=lambda x: x.reliability
        )

        return EvidenceSummary(
            skill_id=skill_id,
            evidence_count=len(skill_evidence),
            weighted_score=round(
                weighted_score,
                4
            ),
            confidence=round(
                confidence,
                4
            ),
            strongest_evidence_type=(
                strongest.evidence_type
            ),
        )

    @staticmethod
    def _calculate_confidence(
        contributions: list[EvidenceContribution],
    ) -> float:

        if not contributions:
            return 0.0

        # Confidence increases with:
        # 1. amount of evidence
        # 2. reliability of evidence

        average_reliability = (
            sum(
                item.reliability
                for item in contributions
            )
            / len(contributions)
        )

        evidence_factor = (
            1 - exp(-0.6 * len(contributions))
        )

        confidence = (
            average_reliability
            * evidence_factor
        )

        return min(
            confidence,
            1.0
        )