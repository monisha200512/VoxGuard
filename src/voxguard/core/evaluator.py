
from src.voxguard.core.policy_engine import PolicyEngine
from src.voxguard.core.invariant_engine import InvariantEngine
from src.voxguard.core.risk_engine import RiskEngine
from src.voxguard.models.schemas import (
    ConversationRequest,
    EvaluationResponse,
)


class ConversationEvaluator:
    """
    Coordinates policy checks, invariant checks,
    and risk aggregation for a conversation.
    """

    def __init__(self):
        self.policy_engine = PolicyEngine()
        self.invariant_engine = InvariantEngine()
        self.risk_engine = RiskEngine()

    def evaluate(
        self,
        request: ConversationRequest,
    ) -> EvaluationResponse:

        # Step 1: Check organisational policies.
        policy_violations = self.policy_engine.evaluate(
            request.turns
        )

        # Step 2: Check platform-level safety invariants.
        invariant_violations = self.invariant_engine.evaluate(
            request.turns
        )

        # Step 3: Combine findings from both engines.
        all_violations = (
            policy_violations + invariant_violations
        )

        # Step 4: Calculate the final call-level risk.
        result = self.risk_engine.evaluate(
            call_id=request.call_id,
            policy_version=request.policy_version,
            violations=all_violations,
        )

        return result
