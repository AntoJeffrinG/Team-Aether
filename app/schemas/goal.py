from pydantic import BaseModel, Field


class GoalState(BaseModel):
    goal_id: str
    target: str
    timeline_months: int | None = None

    priority: int = Field(default=1, ge=1)

    confidence: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0
    )

    status: str = "active"