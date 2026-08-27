from pydantic import BaseModel, Field


class PreferenceState(BaseModel):
    preference: str

    score: float = Field(
        ge=0.0,
        le=1.0
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0
    )

    source: str