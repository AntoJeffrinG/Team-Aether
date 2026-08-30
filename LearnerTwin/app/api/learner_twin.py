from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from LearnerTwin.app.database import get_db
from LearnerTwin.app.schemas.learner_twin import (
    LearnerTwinPatchRequest,
    LearnerTwinResponse,
    OnboardingProfileInput,
)
from LearnerTwin.app.services.learner_twin_service import LearnerTwinService

router = APIRouter(prefix="/api/v1/learner-twin", tags=["learner-twin"])


@router.post(
    "",
    response_model=LearnerTwinResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create or normalize Learner Twin from onboarding profile",
)
def create_or_update_learner_twin(
    payload: OnboardingProfileInput,
    db: Session = Depends(get_db),
) -> LearnerTwinResponse:
    return LearnerTwinService.create_or_replace_twin(db=db, onboarding_data=payload)


@router.get(
    "/{learner_id}",
    response_model=LearnerTwinResponse,
    summary="Get complete normalized Learner Twin state",
)
def get_learner_twin(
    learner_id: str,
    db: Session = Depends(get_db),
) -> LearnerTwinResponse:
    twin = LearnerTwinService.get_twin(db=db, learner_id=learner_id)
    if not twin:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner Twin for id '{learner_id}' not found.",
        )
    return twin


@router.patch(
    "/{learner_id}",
    response_model=LearnerTwinResponse,
    summary="Update Learner Twin state (upserts skills, updates attributes)",
)
def patch_learner_twin(
    learner_id: str,
    payload: LearnerTwinPatchRequest,
    db: Session = Depends(get_db),
) -> LearnerTwinResponse:
    updated = LearnerTwinService.patch_twin(db=db, learner_id=learner_id, patch_data=payload)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Learner Twin for id '{learner_id}' not found.",
        )
    return updated
