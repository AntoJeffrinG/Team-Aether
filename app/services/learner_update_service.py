from app.schemas.answer import AnswerEvaluation
from app.schemas.evidence import Evidence
from app.schemas.skill import SkillState
from app.schemas.uncertainty import SkillUncertainty

from app.services.answer_evidence_adapter import (
    AnswerEvidenceAdapter,
)
from app.services.evidence_service import EvidenceService
from app.services.skill_state_service import SkillStateService
from app.services.uncertainty_service import UncertaintyService


class LearnerUpdateService:

    def __init__(self):

        self.evidence_adapter = (
            AnswerEvidenceAdapter()
        )

        self.evidence_service = (
            EvidenceService()
        )

        self.skill_state_service = (
            SkillStateService()
        )

        self.uncertainty_service = (
            UncertaintyService()
        )
        

    # ==================================================
    # UPDATE LEARNER AFTER DIAGNOSTIC
    # ==================================================

    def update_from_diagnostic(
        self,
        evaluation: AnswerEvaluation,
        existing_evidence: list[Evidence],
        previous_skill_state: SkillState | None = None,
    ) -> tuple[
        Evidence,
        SkillState,
        SkillUncertainty,
    ]:

        # ------------------------------------------
        # STEP 1
        # Convert answer evaluation into evidence
        # ------------------------------------------

        new_evidence = (
            self.evidence_adapter.convert(
                evaluation
            )
        )

        # ------------------------------------------
        # STEP 2
        # Add new evidence to learner's evidence
        # ------------------------------------------

        all_evidence = [
            *existing_evidence,
            new_evidence,
        ]

        # ------------------------------------------
        # STEP 3
        # Aggregate evidence
        # ------------------------------------------

        summary = (
            self.evidence_service.summarize(
                evidence_list=all_evidence,
                skill_id=evaluation.skill_id,
            )
        )

        # ------------------------------------------
        # STEP 4
        # Build updated skill state
        # ------------------------------------------

        skill_name = (
            self._resolve_skill_name(
                evaluation.skill_id
            )
        )

        updated_skill_state = (
            self.skill_state_service.build_state(
                skill_id=evaluation.skill_id,
                skill_name=skill_name,
                summary=summary,
                previous_state=previous_skill_state,
            )
        )

        # ------------------------------------------
        # STEP 5
        # Recalculate uncertainty
        # ------------------------------------------

        updated_uncertainty = (
            self.uncertainty_service.calculate(
                skill_id=evaluation.skill_id,
                evidence=all_evidence,
            )
        )

        return (
            new_evidence,
            updated_skill_state,
            updated_uncertainty,
        )

    # ==================================================
    # SKILL NAME
    # ==================================================

    @staticmethod
    def _resolve_skill_name(
        skill_id: str,
    ) -> str:

        skill_names = {
            "python": "Python",
            "sql": "SQL",
            "machine_learning": (
                "Machine Learning"
            ),
            "deep_learning": (
                "Deep Learning"
            ),
            "data_structures": (
                "Data Structures"
            ),
            "algorithms": "Algorithms",
        }

        return skill_names.get(
            skill_id,
            skill_id.replace(
                "_",
                " ",
            ).title(),
        )