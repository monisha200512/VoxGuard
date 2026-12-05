
from fastapi import APIRouter, HTTPException

from src.voxguard.core.evaluator import ConversationEvaluator
from src.voxguard.models.schemas import (
    ConversationRequest,
    EvaluationResponse,
)
from src.voxguard.storage.repository import AuditRepository

router = APIRouter()

# Initialise these once when the application starts.
evaluator = ConversationEvaluator()
repository = AuditRepository()


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "VoxGuard",
    }


@router.post(
    "/evaluate",
    response_model=EvaluationResponse,
)
def evaluate_conversation(
    request: ConversationRequest,
):
    try:
        result = evaluator.evaluate(request)

        repository.save(
            agent_id=request.agent_id,
            result=result,
        )

        return result

    except ValueError as error:
        # Duplicate call IDs are rejected by the repository.
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Internal evaluation error",
        ) from error


@router.get("/audits/{call_id}")
def get_audit(call_id: str):
    record = repository.get_by_call_id(call_id)

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Audit record not found",
        )

    return record

@router.get("/analytics/summary")
def get_analytics_summary():
    return repository.get_summary()


@router.get("/analytics/agents")
def get_agent_analytics():
    return repository.get_agent_statistics()
