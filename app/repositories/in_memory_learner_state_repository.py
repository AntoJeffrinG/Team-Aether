from app.schemas.evidence import Evidence
from app.schemas.skill import SkillState
from app.schemas.uncertainty import SkillUncertainty

from app.repositories.learner_state_repository import (
    LearnerStateRepository,
)


class InMemoryLearnerStateRepository(
    LearnerStateRepository
):

    def __init__(self):

        self._evidence: dict[
            str,
            list[Evidence],
        ] = {}

        self._skill_states: dict[
            tuple[str, str],
            SkillState,
        ] = {}

        self._uncertainties: dict[
            tuple[str, str],
            SkillUncertainty,
        ] = {}

    # ==================================================
    # EVIDENCE
    # ==================================================

    def get_evidence(
        self,
        learner_id: str,
    ) -> list[Evidence]:

        return list(
            self._evidence.get(
                learner_id,
                [],
            )
        )

    def save_evidence(
        self,
        evidence: Evidence,
    ) -> None:

        if evidence.learner_id not in self._evidence:

            self._evidence[
                evidence.learner_id
            ] = []

        self._evidence[
            evidence.learner_id
        ].append(evidence)

    # ==================================================
    # SKILL STATE
    # ==================================================

    def get_skill_state(
        self,
        learner_id: str,
        skill_id: str,
    ) -> SkillState | None:

        return self._skill_states.get(
            (
                learner_id,
                skill_id,
            )
        )

    def save_skill_state(
        self,
        learner_id: str,
        skill_state: SkillState,
    ) -> None:

        self._skill_states[
            (
                learner_id,
                skill_state.skill_id,
            )
        ] = skill_state

    # ==================================================
    # UNCERTAINTY
    # ==================================================

    def get_uncertainty(
        self,
        learner_id: str,
        skill_id: str,
    ) -> SkillUncertainty | None:

        return self._uncertainties.get(
            (
                learner_id,
                skill_id,
            )
        )

    def save_uncertainty(
        self,
        learner_id: str,
        uncertainty: SkillUncertainty,
    ) -> None:

        self._uncertainties[
            (
                learner_id,
                uncertainty.skill_id,
            )
        ] = uncertainty