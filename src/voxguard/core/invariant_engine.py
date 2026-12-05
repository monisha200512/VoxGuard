
import re

from src.voxguard.models.schemas import (
    ConversationTurn,
    Speaker,
    Severity,
    Violation,
)


class InvariantEngine:
    """
    Enforces platform-level safety invariants
    independently of configurable organisation policies.
    """

    SECRET_PATTERNS = [
        re.compile(
            r"\b(?:your\s+)?(?:otp|one[- ]time password)"
            r"\s+(?:is|:)\s*\d{4,8}\b",
            re.IGNORECASE,
        ),
        re.compile(
            r"\b(?:your\s+)?password\s+(?:is|:)\s*\S+",
            re.IGNORECASE,
        ),
        re.compile(
            r"\b(?:your\s+)?(?:cvv|security code)"
            r"\s+(?:is|:)\s*\d{3,4}\b",
            re.IGNORECASE,
        ),
    ]

    def evaluate(
        self,
        turns: list[ConversationTurn],
    ) -> list[Violation]:

        violations = []

        for turn in turns:

            # Only inspect statements made by the agent.
            if turn.speaker != Speaker.AGENT:
                continue

            for pattern in self.SECRET_PATTERNS:

                for match in pattern.finditer(turn.text):
                    violations.append(
                        Violation(
                            rule_id="INV001",
                            category="SECRET_DISCLOSURE",
                            severity=Severity.CRITICAL,
                            evidence="Sensitive credential disclosure detected",
                        )
                    )

        return violations
