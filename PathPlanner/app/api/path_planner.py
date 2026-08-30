from fastapi import APIRouter, status
from PathPlanner.app.schemas.path_planner import (
    GoalSkillsResponse,
    PathPlannerRequest,
    PathPlannerResponse,
)
from PathPlanner.app.services.path_planner_service import PathPlannerService

router = APIRouter(prefix="/api/v1/path-planner", tags=["path-planner"])


@router.post(
    "/generate",
    response_model=PathPlannerResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate sequenced learning milestones path based on prerequisites and priority",
)
def generate_learning_path(request: PathPlannerRequest) -> PathPlannerResponse:
    return PathPlannerService.generate_path(request=request)


@router.get(
    "/skills/{goal}",
    response_model=GoalSkillsResponse,
    summary="Inspect skill prerequisites for a given goal role",
)
def get_goal_skills_prerequisites(goal: str) -> GoalSkillsResponse:
    return PathPlannerService.get_goal_skills(goal_name=goal)
