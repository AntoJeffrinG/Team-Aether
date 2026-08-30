import logging
from fastapi import FastAPI
from LearnerTwin.app.database import Base, engine
from LearnerTwin.app.api.learner_twin import router as learner_twin_router

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(name)s — %(message)s")

# Create tables if not already created
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Aether Learner Twin Service",
    description="Normalized learner state engine for Aether adaptive learning platform.",
    version="1.0.0",
)

app.include_router(learner_twin_router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "learner-twin"}
