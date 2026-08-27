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

from app.repositories.learner_state_repository import (
    LearnerStateRepository,
)


class LearnerUpdateService:

    def __init__(
        self,
        repository: LearnerStateRepository | None = None,
    ):

        self.repository = repository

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
        existing_evidence: list[Evidence] | None = None,
        previous_skill_state: SkillState | None = None,
    ) -> tuple[
        Evidence,
        SkillState,
        SkillUncertainty,
    ]:

        # ------------------------------------------
        # STEP 1
        # Retrieve persisted learner state
        # ------------------------------------------

        if self.repository is not None:

            stored_evidence = (
                self.repository.get_evidence(
                    evaluation.learner_id
                )
            )

            stored_skill_state = (
                self.repository.get_skill_state(
                    evaluation.learner_id,
                    evaluation.skill_id,
                )
            )

            # Repository state takes precedence when
            # available.

            if stored_evidence:
                existing_evidence = stored_evidence

            if stored_skill_state is not None:
                previous_skill_state = (
                    stored_skill_state
                )

        # ------------------------------------------
        # STEP 2
        # Normalize evidence input
        # ------------------------------------------

        if existing_evidence is None:
            existing_evidence = []

        # ------------------------------------------
        # STEP 3
        # Convert answer evaluation into evidence
        # ------------------------------------------

        new_evidence = (
            self.evidence_adapter.convert(
                evaluation
            )
        )

        # ------------------------------------------
        # STEP 4
        # Add new evidence
        # ------------------------------------------

        all_evidence = [
            *existing_evidence,
            new_evidence,
        ]

        # ------------------------------------------
        # STEP 5
        # Aggregate evidence
        # ------------------------------------------

        summary = (
            self.evidence_service.summarize(
                evidence_list=all_evidence,
                skill_id=evaluation.skill_id,
            )
        )

        # ------------------------------------------
        # STEP 6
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
        # STEP 7
        # Recalculate uncertainty
        # ------------------------------------------

        updated_uncertainty = (
            self.uncertainty_service.calculate(
                skill_id=evaluation.skill_id,
                evidence=all_evidence,
            )
        )

        # ------------------------------------------
        # STEP 8
        # Persist updated learner intelligence
        # ------------------------------------------

        if self.repository is not None:

            self.repository.save_evidence(
                new_evidence
            )

            self.repository.save_skill_state(
                evaluation.learner_id,
                updated_skill_state,
            )

            self.repository.save_uncertainty(
                evaluation.learner_id,
                updated_uncertainty,
            )

        # ------------------------------------------
        # STEP 9
        # Return intelligence result
        # ------------------------------------------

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