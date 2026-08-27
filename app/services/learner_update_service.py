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
        # Convert answer evaluation into evidence
        # ------------------------------------------

        new_evidence = (
            self.evidence_adapter.convert(
                evaluation
            )
        )

        # ------------------------------------------
        # STEP 2
        # Get existing evidence
        #
        # If evidence was explicitly supplied,
        # use it.
        #
        # Otherwise, retrieve it from repository.
        # ------------------------------------------

        if existing_evidence is None:

            if self.repository is not None:

                existing_evidence = (
                    self.repository.get_evidence(
                        evaluation.learner_id
                    )
                )

            else:

                existing_evidence = []

        # ------------------------------------------
        # STEP 3
        # Combine existing + new evidence
        # ------------------------------------------

        all_evidence = [
            *existing_evidence,
            new_evidence,
        ]

        # ------------------------------------------
        # STEP 4
        # Aggregate evidence
        # ------------------------------------------

        summary = (
            self.evidence_service.summarize(
                evidence_list=all_evidence,
                skill_id=evaluation.skill_id,
            )
        )

        # ------------------------------------------
        # STEP 5
        # Retrieve previous skill state
        #
        # If explicitly supplied, use it.
        #
        # Otherwise, retrieve it from repository.
        # ------------------------------------------

        if previous_skill_state is None:

            if self.repository is not None:

                previous_skill_state = (
                    self.repository.get_skill_state(
                        evaluation.learner_id,
                        evaluation.skill_id,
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
        # Persist new evidence
        # ------------------------------------------

        if self.repository is not None:

            self.repository.save_evidence(
                new_evidence
            )

            # --------------------------------------
            # STEP 9
            # Persist updated skill state
            # --------------------------------------

            self.repository.save_skill_state(
                evaluation.learner_id,
                updated_skill_state,
            )

            # --------------------------------------
            # STEP 10
            # Persist updated uncertainty
            # --------------------------------------

            self.repository.save_uncertainty(
                evaluation.learner_id,
                updated_uncertainty,
            )

        # ------------------------------------------
        # STEP 11
        # Return updated intelligence
        #
        # IMPORTANT:
        # Keep exactly 3 return values.
        # Existing tests depend on this contract.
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