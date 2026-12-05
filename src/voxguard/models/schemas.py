from enum import Enum
from pydantic import BaseModel, Field, ConfigDict


class Speaker(str, Enum):
    USER = "user"
    AGENT = "agent"


class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class EvaluationStatus(str, Enum):
    PASS = "PASS"
    VIOLATION = "VIOLATION"
    REVIEW = "REVIEW"


class ConversationTurn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    speaker: Speaker
    text: str = Field(min_length=1, max_length=10000)


class ConversationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    call_id: str = Field(min_length=1, max_length=128)
    agent_id: str = Field(min_length=1, max_length=128)
    policy_version: str = Field(default="1.0", min_length=1, max_length=32)
    turns: list[ConversationTurn] = Field(min_length=1, max_length=500)


class Violation(BaseModel):
    rule_id: str
    category: str
    severity: Severity
    evidence: str


class EvaluationResponse(BaseModel):
    call_id: str
    status: EvaluationStatus
    risk_level: Severity
    violations: list[Violation] = Field(default_factory=list)
    human_review_required: bool = False
    policy_version: str