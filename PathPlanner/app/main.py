import logging
from fastapi import FastAPI
from PathPlanner.app.api.path_planner import router as path_planner_router

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(name)s — %(message)s")

app = FastAPI(
    title="Aether Path Planner",
    description="Prerequisite-aware, prioritized learning path sequencing engine for Aether.",
    version="1.0.0",
)

app.include_router(path_planner_router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "path-planner"}
