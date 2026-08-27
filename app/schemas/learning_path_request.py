from pydantic import BaseModel

from app.schemas.skill import SkillState
from app.schemas.uncertainty import SkillUncertainty


class LearningPathRequest(BaseModel):
    """
    Request for generating a personalized
    learning path from learner intelligence.
    """

    learner_id: str

    skill_states: list[SkillState]

    uncertainties: list[SkillUncertainty]