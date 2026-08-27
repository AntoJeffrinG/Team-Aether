from datetime import datetime

from app.schemas.evidence import EvidenceSummary
from app.schemas.skill import SkillState, SkillStatus


class SkillStateService:

    def build_state(
        self,
        skill_id: str,
        skill_name: str,
        summary: EvidenceSummary,
        previous_state: SkillState | None = None,
    ) -> SkillState:

        mastery = summary.weighted_score
        confidence = summary.confidence

        status = self._determine_status(
            mastery=mastery,
            confidence=confidence,
            evidence_count=summary.evidence_count,
        )

        previous_mastery = (
            previous_state.mastery
            if previous_state
            else None
        )

        if previous_mastery is None:
            mastery_change = 0.0
        else:
            mastery_change = (
                mastery - previous_mastery
            )

        evidence_types = []

        if summary.strongest_evidence_type:
            evidence_types.append(
                summary.strongest_evidence_type.value
            )

        return SkillState(
            skill_id=skill_id,
            skill_name=skill_name,
            mastery=round(mastery, 4),
            confidence=round(confidence, 4),
            status=status,
            evidence_count=summary.evidence_count,
            last_evaluated=datetime.now(),
            previous_mastery=previous_mastery,
            mastery_change=round(
                mastery_change,
                4
            ),
            evidence_types=evidence_types,
        )

    @staticmethod
    def _determine_status(
        mastery: float,
        confidence: float,
        evidence_count: int,
    ) -> SkillStatus:

        # No evidence
        if evidence_count == 0:
            return SkillStatus.UNKNOWN

        # Evidence exists but confidence is low
        if confidence < 0.40:
            return SkillStatus.UNVERIFIED

        # Skill level classification
        if mastery < 0.50:
            return SkillStatus.DEVELOPING

        if mastery < 0.75:
            return SkillStatus.PROFICIENT

        return SkillStatus.STRONG