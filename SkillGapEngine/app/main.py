import logging
from fastapi import FastAPI
from SkillGapEngine.app.api.skill_gap import router as skill_gap_router

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(name)s — %(message)s")

app = FastAPI(
    title="Aether Skill Gap Engine",
    description="Deterministic skill gap analysis engine for Aether adaptive learning platform.",
    version="1.0.0",
)

app.include_router(skill_gap_router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "skill-gap-engine"}
