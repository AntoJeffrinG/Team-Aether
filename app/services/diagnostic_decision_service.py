from app.schemas.diagnostic_decision import (
    DiagnosticDecision,
    DiagnosticDecisionResult,
)


class DiagnosticDecisionService:

    def decide(
        self,
        skill_state,
        uncertainty,
    ) -> DiagnosticDecisionResult:

        information_need = (
            self._calculate_information_need(
                uncertainty
            )
        )

        # ------------------------------------------
        # HIGH INFORMATION NEED
        # ------------------------------------------

        if information_need >= 0.50:

            return DiagnosticDecisionResult(
                decision=(
                    DiagnosticDecision.ASK_ANOTHER
                ),
                reason=self._build_reason(
                    uncertainty
                ),
                priority=information_need,
                target_skill=(
                    skill_state.skill_id
                ),
                target_area=(
                    self._determine_target_area(
                        skill_state
                    )
                ),
                information_need=information_need,
            )

        # ------------------------------------------
        # SUFFICIENT INFORMATION
        # ------------------------------------------

        return DiagnosticDecisionResult(
            decision=DiagnosticDecision.READY,
            reason=(
                "Current evidence provides "
                "sufficient confidence for "
                "learning-path planning."
            ),
            priority=information_need,
            target_skill=(
                skill_state.skill_id
            ),
            target_area="none",
            information_need=information_need,
        )

    # ==================================================
    # INFORMATION NEED
    # ==================================================

    @staticmethod
    def _calculate_information_need(
        uncertainty,
    ) -> float:

        uncertainty_weight = 0.45
        confidence_gap_weight = 0.30
        verification_weight = 0.25

        confidence_gap = (
            1.0
            - uncertainty.confidence
        )

        information_need = (
            uncertainty.uncertainty
            * uncertainty_weight
            +
            confidence_gap
            * confidence_gap_weight
            +
            uncertainty.verification_gap
            * verification_weight
        )

        return round(
            min(
                max(
                    information_need,
                    0.0,
                ),
                1.0,
            ),
            4,
        )

    # ==================================================
    # TARGET AREA
    # ==================================================

    @staticmethod
    def _determine_target_area(
        skill_state,
    ) -> str:

        # Initial version:
        # target the broader skill rather than
        # assuming a specific weakness.

        if skill_state.mastery >= 0.80:

            return "depth_and_transfer"

        if skill_state.mastery >= 0.50:

            return "core_application"

        return "fundamentals"

    # ==================================================
    # REASON
    # ==================================================

    @staticmethod
    def _build_reason(
        uncertainty,
    ) -> str:

        reasons = []

        if uncertainty.evidence_count < 3:

            reasons.append(
                "limited evidence"
            )

        if uncertainty.verification_gap > 0.30:

            reasons.append(
                "insufficient objective verification"
            )

        if uncertainty.confidence < 0.60:

            reasons.append(
                "low confidence in the current skill estimate"
            )

        if not reasons:

            reasons.append(
                "additional evidence would reduce uncertainty"
            )

        return (
            "Another diagnostic is recommended because "
            + ", ".join(reasons)
            + "."
        )