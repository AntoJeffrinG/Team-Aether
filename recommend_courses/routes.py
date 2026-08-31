from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from .service import recommend_courses
from .schemas import RecommendResponse
from .db import get_db

router = APIRouter(prefix="/api/v1/recommend-courses", tags=["Recommend Courses"])

@router.get("/", response_model=RecommendResponse)
async def get_recommendations(
    skill_name: str = Query(..., description="Name of the skill to retrieve courses for"),
    skill_rank: float = Query(0.5, ge=0.0, le=1.0, description="Skill proficiency (0‑1) to bias similarity"),
    db: Session = Depends(get_db),
):
    """Return the top 5 courses most relevant to the supplied skill.
    The endpoint is lightweight – it computes similarity on‑the‑fly using the pre‑generated
    random embeddings stored for each course.
    """
    try:
        courses = recommend_courses(skill_name=skill_name, skill_rank=skill_rank, top_k=5)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Course recommendation failed: {exc}")
    return RecommendResponse(
        skill_name=skill_name,
        skill_rank=skill_rank,
        courses=courses,
    )
