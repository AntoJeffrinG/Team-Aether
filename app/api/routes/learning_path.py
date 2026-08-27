from fastapi import APIRouter

from app.schemas.learning_path import LearningPath
from app.schemas.learning_path_request import (
    LearningPathRequest,
)

from app.services.learning_path_service import (
    LearningPathService,
)


router = APIRouter(
    prefix="/learner/learning-path",
    tags=["Learning Path"],
)


@router.post(
    "",
    response_model=LearningPath,
)
def generate_learning_path(
    request: LearningPathRequest,
) -> LearningPath:

    service = LearningPathService()

    return service.build_path(
        learner_id=request.learner_id,
        skill_states=request.skill_states,
        uncertainties=request.uncertainties,
    )