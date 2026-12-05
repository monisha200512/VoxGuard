
import pytest
from pydantic import ValidationError

from src.voxguard.models.schemas import (
    ConversationRequest,
    Speaker,
)


def test_valid_conversation():
    request = ConversationRequest(
        call_id="CALL_001",
        agent_id="AGENT_01",
        turns=[
            {"speaker": "user", "text": "Hello"},
            {"speaker": "agent", "text": "How can I help?"}
        ]
    )

    assert request.call_id == "CALL_001"
    assert request.turns[0].speaker == Speaker.USER


def test_invalid_speaker():
    with pytest.raises(ValidationError):
        ConversationRequest(
            call_id="CALL_002",
            agent_id="AGENT_01",
            turns=[
                {"speaker": "robot", "text": "Hello"}
            ]
        )


def test_empty_transcript():
    with pytest.raises(ValidationError):
        ConversationRequest(
            call_id="CALL_003",
            agent_id="AGENT_01",
            turns=[]
        )


def test_unexpected_field_rejected():
    with pytest.raises(ValidationError):
        ConversationRequest(
            call_id="CALL_004",
            agent_id="AGENT_01",
            unknown_field="unexpected",
            turns=[
                {"speaker": "user", "text": "Hello"}
            ]
        )
