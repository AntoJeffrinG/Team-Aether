from enum import Enum

from pydantic import BaseModel


class DiagnosticDecision(str, Enum):

    ASK_ANOTHER = "ASK_ANOTHER_DIAGNOSTIC"

    READY = "READY_FOR_PATH_PLANNING"


class DiagnosticDecisionResult(BaseModel):

    decision: DiagnosticDecision

    reason: str

    priority: float

    target_skill: str

    target_area: str

    information_need: float