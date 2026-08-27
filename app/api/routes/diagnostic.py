from fastapi import APIRouter

from app.schemas.diagnostic_answer import (
    DiagnosticAnswerRequest,
    DiagnosticAnswerResponse,
)

from app.services.answer_evaluation_service import (
    AnswerEvaluationService,
)

from app.services.learner_update_service import (
    LearnerUpdateService,
)

from app.services.diagnostic_decision_service import (
    DiagnosticDecisionService,
)


router = APIRouter(
    prefix="/learner/diagnostic",
    tags=["Diagnostic"],
)


@router.post(
    "/answer",
    response_model=DiagnosticAnswerResponse,
)
def submit_diagnostic_answer(
    request: DiagnosticAnswerRequest,
):
    """
    Process a learner's diagnostic answer.

    AETHER Diagnostic Intelligence Pipeline:

        Learner Answer
              ↓
        Answer Evaluation
              ↓
        Evidence Creation
              ↓
        Evidence Aggregation
              ↓
        Skill State Update
              ↓
        Uncertainty Update
              ↓
        Diagnostic Decision
              ↓
        Intelligence Response
    """

    # ==================================================
    # STEP 1 — EVALUATE LEARNER ANSWER
    # ==================================================

    evaluator = AnswerEvaluationService()

    evaluation = evaluator.evaluate(
        question=request.question,
        learner_id=request.learner_id,
        answer=request.answer,
    )

    # ==================================================
    # STEP 2 — UPDATE LEARNER INTELLIGENCE
    # ==================================================

    updater = LearnerUpdateService()

    (
        new_evidence,
        updated_skill_state,
        updated_uncertainty,
    ) = updater.update_from_diagnostic(
        evaluation=evaluation,
        existing_evidence=request.existing_evidence,
        previous_skill_state=request.previous_skill_state,
    )

    # ==================================================
    # STEP 3 — MAKE DIAGNOSTIC DECISION
    # ==================================================

    decision_service = DiagnosticDecisionService()

    decision = decision_service.decide(
        skill_state=updated_skill_state,
        uncertainty=updated_uncertainty,
    )

    # ==================================================
    # STEP 4 — EXTRACT DECISION
    # ==================================================

    next_action = decision.decision.value

    message = decision.reason

    # ==================================================
    # STEP 5 — RETURN INTELLIGENCE RESULT
    # ==================================================

    return DiagnosticAnswerResponse(
        learner_id=request.learner_id,

        evaluation=evaluation.model_dump(),

        new_evidence=new_evidence,

        updated_skill_state=updated_skill_state,

        updated_uncertainty=updated_uncertainty,

        next_action=next_action,

        message=message,
    )