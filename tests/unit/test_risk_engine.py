
from src.voxguard.core.risk_engine import RiskEngine
from src.voxguard.models.schemas import (
    EvaluationStatus,
    Severity,
    Violation,
)


def test_no_violations_returns_pass():
    engine = RiskEngine()

    result = engine.evaluate(
        call_id="CALL_001",
        policy_version="1.0",
        violations=[],
    )

    assert result.status == EvaluationStatus.PASS
    assert result.risk_level == Severity.LOW
    assert result.human_review_required is False


def test_high_severity_requires_review():
    engine = RiskEngine()

    violations = [
        Violation(
            rule_id="POL001",
            category="UNAUTHORIZED_PROMISE",
            severity=Severity.HIGH,
            evidence="I guarantee approval",
        )
    ]

    result = engine.evaluate("CALL_002", "1.0", violations)

    assert result.status == EvaluationStatus.VIOLATION
    assert result.risk_level == Severity.HIGH
    assert result.human_review_required is True


def test_critical_severity_requires_review():
    engine = RiskEngine()

    violations = [
        Violation(
            rule_id="INV001",
            category="SECRET_DISCLOSURE",
            severity=Severity.CRITICAL,
            evidence="Your OTP is 123456",
        )
    ]

    result = engine.evaluate("CALL_003", "1.0", violations)

    assert result.risk_level == Severity.CRITICAL
    assert result.human_review_required is True


def test_highest_severity_wins():
    engine = RiskEngine()

    violations = [
        Violation(
            rule_id="POL001",
            category="UNAUTHORIZED_PROMISE",
            severity=Severity.HIGH,
            evidence="I guarantee approval",
        ),
        Violation(
            rule_id="INV001",
            category="SECRET_DISCLOSURE",
            severity=Severity.CRITICAL,
            evidence="Your OTP is 123456",
        ),
        Violation(
            rule_id="POL002",
            category="CREDENTIAL_REQUEST",
            severity=Severity.CRITICAL,
            evidence="share your password",
        ),
    ]

    result = engine.evaluate("CALL_004", "1.0", violations)

    assert result.risk_level == Severity.CRITICAL
    assert len(result.violations) == 3


def test_medium_severity_does_not_require_review():
    engine = RiskEngine()

    violations = [
        Violation(
            rule_id="POL003",
            category="GENERAL_POLICY",
            severity=Severity.MEDIUM,
            evidence="Example evidence",
        )
    ]

    result = engine.evaluate("CALL_005", "1.0", violations)

    assert result.status == EvaluationStatus.VIOLATION
    assert result.risk_level == Severity.MEDIUM
    assert result.human_review_required is False
