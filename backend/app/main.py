from fastapi import FastAPI

app = FastAPI(
    title="Aether Conversation API",
    description="Conversation layer for the Aether personalized learning platform.",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    """
    Basic health endpoint used to verify that
    the Conversation Layer service is running.
    """
    return {
        "status": "ok",
        "service": "conversation-layer",
    }