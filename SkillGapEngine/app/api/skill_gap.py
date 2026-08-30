from fastapi import APIRouter, status
from SkillGapEngine.app.schemas.skill_gap import SkillGapAnalysisRequest, SkillGapAnalysisResponse
from SkillGapEngine.app.services.skill_gap_service import SkillGapService

router = APIRouter(prefix="/api/v1/skill-gap", tags=["skill-gap"])


@router.post(
    "/analyze",
    response_model=SkillGapAnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze learner skill gaps against target goal requirements",
)
def analyze_skill_gap(request: SkillGapAnalysisRequest) -> SkillGapAnalysisResponse:
    return SkillGapService.analyze_skill_gap(request=request)
