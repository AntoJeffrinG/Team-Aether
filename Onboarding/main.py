import logging
from fastapi import FastAPI, HTTPException
from .schemas import ChatRequest, ChatResponse
from .service import handle_message

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(name)s — %(message)s")

app = FastAPI(title="Aether Onboarding", version="1.0.0")


@app.post("/api/v1/onboarding/chat", response_model=ChatResponse)
async def chat(body: ChatRequest) -> ChatResponse:
    if not body.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    try:
        return await handle_message(session_id=body.session_id, user_message=body.message.strip())
    except Exception as exc:
        logging.getLogger(__name__).error("Error: %s", exc, exc_info=True)
        raise HTTPException(status_code=503, detail="Aether is temporarily unavailable.")


@app.get("/health")
async def health():
    return {"status": "ok"}
