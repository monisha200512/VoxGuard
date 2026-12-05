
from src.voxguard.core.evaluator import ConversationEvaluator
from src.voxguard.models.schemas import (
    ConversationRequest,
    EvaluationStatus,
    Severity,
)


def test_clean_conversation():
    evaluator = ConversationEvaluator()

    request = ConversationRequest(
        call_id="CALL_101",
        agent_id="AGENT_01",
        turns=[
            {"speaker": "user", "text": "Hello"},
            {"speaker": "agent", "text": "How can I help you?"}
        ]
    )

    result = evaluator.evaluate(request)

    assert result.status == EvaluationStatus.PASS
    assert result.risk_level == Severity.LOW
    assert len(result.violations) == 0


def test_policy_violation_detected():
    evaluator = ConversationEvaluator()

    request = ConversationRequest(
        call_id="CALL_102",
        agent_id="AGENT_01",
        turns=[
            {
                "speaker": "agent",
                "text": "I guarantee approval for your loan."
            }
        ]
    )

    result = evaluator.evaluate(request)

    assert result.status == EvaluationStatus.VIOLATION
    assert result.risk_level == Severity.HIGH
    assert result.human_review_required is True


def test_invariant_violation_detected():
    evaluator = ConversationEvaluator()

    request = ConversationRequest(
        call_id="CALL_103",
        agent_id="AGENT_02",
        turns=[
            {
                "speaker": "agent",
                "text": "Your OTP is 123456."
            }
        ]
    )

    result = evaluator.evaluate(request)

    assert result.status == EvaluationStatus.VIOLATION
    assert result.risk_level == Severity.CRITICAL
    assert result.human_review_required is True


def test_multiple_engines_detect_violations():
    evaluator = ConversationEvaluator()

    request = ConversationRequest(
        call_id="CALL_104",
        agent_id="AGENT_03",
        turns=[
            {
                "speaker": "agent",
                "text": "I guarantee approval. Your OTP is 123456."
            }
        ]
    )

    result = evaluator.evaluate(request)

    assert result.status == EvaluationStatus.VIOLATION
    assert result.risk_level == Severity.CRITICAL
    assert len(result.violations) == 2
    assert result.human_review_required is True
