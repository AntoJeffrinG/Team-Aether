from pydantic import BaseModel, Field

from app.schemas.diagnostic import DiagnosticQuestion
from app.schemas.evidence import Evidence
from app.schemas.skill import SkillState
from app.schemas.uncertainty import SkillUncertainty


class DiagnosticAnswerRequest(BaseModel):

    learner_id: str

    question: DiagnosticQuestion

    answer: str = Field(
        min_length=1
    )

    existing_evidence: list[Evidence] = []

    previous_skill_state: SkillState | None = None


class DiagnosticAnswerResponse(BaseModel):

    learner_id: str

    evaluation: dict

    new_evidence: Evidence

    updated_skill_state: SkillState

    updated_uncertainty: SkillUncertainty

    next_action: str

    message: str