from abc import ABC, abstractmethod

from app.schemas.evidence import Evidence
from app.schemas.skill import SkillState
from app.schemas.uncertainty import SkillUncertainty


class LearnerStateRepository(ABC):
    """
    Interface for storing and retrieving learner intelligence state.
    """

    @abstractmethod
    def get_evidence(
        self,
        learner_id: str,
    ) -> list[Evidence]:
        pass

    @abstractmethod
    def save_evidence(
        self,
        evidence: Evidence,
    ) -> None:
        pass

    @abstractmethod
    def get_skill_state(
        self,
        learner_id: str,
        skill_id: str,
    ) -> SkillState | None:
        pass

    @abstractmethod
    def save_skill_state(
        self,
        learner_id: str,
        skill_state: SkillState,
    ) -> None:
        pass

    @abstractmethod
    def get_uncertainty(
        self,
        learner_id: str,
        skill_id: str,
    ) -> SkillUncertainty | None:
        pass

    @abstractmethod
    def save_uncertainty(
        self,
        learner_id: str,
        uncertainty: SkillUncertainty,
    ) -> None:
        pass