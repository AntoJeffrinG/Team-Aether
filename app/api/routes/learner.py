from fastapi import APIRouter

from app.schemas.conversation import ConversationContext
from app.services.context_service import ContextIngestionService


router = APIRouter(
    prefix="/learner",
    tags=["Learner"],
)


service = ContextIngestionService()


@router.post("/context")
def ingest_context(
    context: ConversationContext,
):

    learner_state, evidence = service.process(
        context
    )

    return {
        "learner_state": learner_state,
        "evidence": evidence,
    }