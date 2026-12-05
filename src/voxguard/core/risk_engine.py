
from src.voxguard.models.schemas import (
    EvaluationResponse,
    EvaluationStatus,
    Severity,
    Violation,
)


class RiskEngine:
    """
    Aggregates detected violations into a call-level risk assessment.
    """

    SEVERITY_ORDER = {
        Severity.LOW: 1,
        Severity.MEDIUM: 2,
        Severity.HIGH: 3,
        Severity.CRITICAL: 4,
    }

    def evaluate(
        self,
        call_id: str,
        policy_version: str,
        violations: list[Violation],
    ) -> EvaluationResponse:

        # No violations means the call passed the current checks.
        if not violations:
            return EvaluationResponse(
                call_id=call_id,
                status=EvaluationStatus.PASS,
                risk_level=Severity.LOW,
                violations=[],
                human_review_required=False,
                policy_version=policy_version,
            )

        # Select the highest severity among all findings.
        highest_severity = max(
            (violation.severity for violation in violations),
            key=lambda severity: self.SEVERITY_ORDER[severity],
        )

        # High and critical findings require human review.
        human_review_required = highest_severity in {
            Severity.HIGH,
            Severity.CRITICAL,
        }

        return EvaluationResponse(
            call_id=call_id,
            status=EvaluationStatus.VIOLATION,
            risk_level=highest_severity,
            violations=violations,
            human_review_required=human_review_required,
            policy_version=policy_version,
        )
