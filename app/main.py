from fastapi import FastAPI

from app.api.routes.diagnostic import (
    router as diagnostic_router,
)

from app.api.routes.health import router as health_router

from app.api.routes.learner import (
    router as learner_router,
)

from app.api.routes.learning_path import (
    router as learning_path_router,
)


app = FastAPI(
    title="AETHER Learner Intelligence",
    description="Learner intelligence backend for AETHER",
    version="0.1.0",
)


app.include_router(
    health_router
)

app.include_router(
    learner_router
)

app.include_router(
    diagnostic_router
)

app.include_router(
    learning_path_router
)


@app.get("/")
def root():
    return {
        "service": "AETHER Learner Intelligence",
        "version": "0.1.0",
        "status": "running",
    }