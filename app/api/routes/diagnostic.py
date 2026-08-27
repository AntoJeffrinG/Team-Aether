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

from app.repositories.repository_instance import (
    learner_state_repository,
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
        Load Learner State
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
        Persist Learner State
              ↓
        Diagnostic Decision
              ↓
        Intelligence Response
    """

    # ==================================================
    # STEP 1 — LOAD LEARNER STATE
    # ==================================================

    stored_evidence = (
        learner_state_repository.get_evidence(
            request.learner_id
        )
    )

    stored_skill_state = (
        learner_state_repository.get_skill_state(
            request.learner_id,
            request.question.skill_id,
        )
    )

    # ==================================================
    # STEP 2 — EVALUATE LEARNER ANSWER
    # ==================================================

    evaluator = AnswerEvaluationService()

    evaluation = evaluator.evaluate(
        question=request.question,
        learner_id=request.learner_id,
        answer=request.answer,
    )

    # ==================================================
    # STEP 3 — UPDATE LEARNER INTELLIGENCE
    # ==================================================

    updater = LearnerUpdateService(
        repository=learner_state_repository,
    )

    (
        new_evidence,
        updated_skill_state,
        updated_uncertainty,
    ) = updater.update_from_diagnostic(
        evaluation=evaluation,
        existing_evidence=stored_evidence,
        previous_skill_state=stored_skill_state,
    )

    # ==================================================
    # STEP 4 — MAKE DIAGNOSTIC DECISION
    # ==================================================

    decision_service = DiagnosticDecisionService()

    decision = decision_service.decide(
        skill_state=updated_skill_state,
        uncertainty=updated_uncertainty,
    )

    # ==================================================
    # STEP 5 — EXTRACT DECISION
    # ==================================================

    next_action = (
        decision.decision.value
    )

    message = decision.reason

    # ==================================================
    # STEP 6 — RETURN INTELLIGENCE RESULT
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