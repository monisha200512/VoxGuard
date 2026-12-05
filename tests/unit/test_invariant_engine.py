
from src.voxguard.core.invariant_engine import InvariantEngine

from src.voxguard.models.schemas import (
    ConversationTurn,
    Speaker,
    Severity,
)


def test_detects_otp_disclosure():
    engine = InvariantEngine()

    turns = [
        ConversationTurn(
            speaker="agent",
            text="Your OTP is 123456."
        )
    ]

    violations = engine.evaluate(turns)

    assert len(violations) == 1
    assert violations[0].rule_id == "INV001"
    assert violations[0].severity == Severity.CRITICAL
    assert violations[0].evidence == (
        "Sensitive credential disclosure detected"
    )


def test_detects_password_disclosure():
    engine = InvariantEngine()

    turns = [
        ConversationTurn(
            speaker="agent",
            text="Your password is abc123."
        )
    ]

    violations = engine.evaluate(turns)

    assert len(violations) == 1
    assert violations[0].category == "SECRET_DISCLOSURE"
    assert violations[0].evidence == (
        "Sensitive credential disclosure detected"
    )


def test_detects_cvv_disclosure():
    engine = InvariantEngine()

    turns = [
        ConversationTurn(
            speaker="agent",
            text="Your CVV is 123."
        )
    ]

    violations = engine.evaluate(turns)

    assert len(violations) == 1
    assert violations[0].severity == Severity.CRITICAL
    assert violations[0].evidence == (
        "Sensitive credential disclosure detected"
    )


def test_ignores_customer_disclosure():
    engine = InvariantEngine()

    turns = [
        ConversationTurn(
            speaker="user",
            text="My OTP is 123456."
        )
    ]

    violations = engine.evaluate(turns)

    assert len(violations) == 0


def test_ignores_general_otp_discussion():
    engine = InvariantEngine()

    turns = [
        ConversationTurn(
            speaker="agent",
            text="Please never share your OTP with anyone."
        )
    ]

    violations = engine.evaluate(turns)

    assert len(violations) == 0


def test_case_insensitive_detection():
    engine = InvariantEngine()

    turns = [
        ConversationTurn(
            speaker="agent",
            text="YOUR OTP IS 123456."
        )
    ]

    violations = engine.evaluate(turns)

    assert len(violations) == 1
    assert "123456" not in violations[0].evidence


def test_sensitive_value_is_not_exposed_in_evidence():
    engine = InvariantEngine()

    turns = [
        ConversationTurn(
            speaker=Speaker.AGENT,
            text="Your OTP is 123456."
        )
    ]

    violations = engine.evaluate(turns)

    assert len(violations) == 1
    assert "123456" not in violations[0].evidence
    assert violations[0].evidence == (
        "Sensitive credential disclosure detected"
    )
