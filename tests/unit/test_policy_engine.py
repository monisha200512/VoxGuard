
from src.voxguard.core.policy_engine import PolicyEngine
from src.voxguard.models.schemas import (
    ConversationTurn,
    Speaker,
    Severity,
)


def test_detects_unauthorized_promise():
    engine = PolicyEngine()

    turns = [
        ConversationTurn(
            speaker="agent",
            text="I guarantee approval for your loan."
        )
    ]

    violations = engine.evaluate(turns)

    assert len(violations) == 1
    assert violations[0].rule_id == "POL001"
    assert violations[0].severity == Severity.HIGH
    assert violations[0].evidence == "I guarantee approval"


def test_detects_credential_request():
    engine = PolicyEngine()

    turns = [
        ConversationTurn(
            speaker="agent",
            text="Please share your password with me."
        )
    ]

    violations = engine.evaluate(turns)

    assert len(violations) == 1
    assert violations[0].rule_id == "POL002"
    assert violations[0].severity == Severity.CRITICAL


def test_ignores_user_statements():
    engine = PolicyEngine()

    turns = [
        ConversationTurn(
            speaker="user",
            text="The agent told me they guarantee approval."
        )
    ]

    violations = engine.evaluate(turns)

    assert len(violations) == 0


def test_matching_is_case_insensitive():
    engine = PolicyEngine()

    turns = [
        ConversationTurn(
            speaker="agent",
            text="I GUARANTEE APPROVAL."
        )
    ]

    violations = engine.evaluate(turns)

    assert len(violations) == 1


def test_no_false_match_inside_longer_word():
    engine = PolicyEngine()

    turns = [
        ConversationTurn(
            speaker="agent",
            text="This is an unguaranteed approval process."
        )
    ]

    violations = engine.evaluate(turns)

    assert len(violations) == 0
