from pydantic import BaseModel
from typing import List

class CourseResponse(BaseModel):
    id: int
    title: str
    description: str
    domain: str
    url: str

    class Config:
        orm_mode = True

class RecommendRequest(BaseModel):
    skill_name: str
    skill_rank: float = 0.5  # 0.0 – 1.0 bias

class RecommendResponse(BaseModel):
    skill_name: str
    skill_rank: float
    courses: List[CourseResponse]

    class Config:
        orm_mode = True
