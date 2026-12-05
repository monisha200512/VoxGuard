
import json
import re
from pathlib import Path

from src.voxguard.models.schemas import (
    ConversationTurn,
    Speaker,
    Severity,
    Violation,
)


class PolicyEngine:

    def __init__(self, policy_path=None):
        if policy_path is None:
            policy_path = (
                Path(__file__).parent.parent
                / "config"
                / "policies.json"
            )

        self.policy_path = Path(policy_path)
        self.rules = self._load_policies()

    def _load_policies(self):
        with self.policy_path.open("r", encoding="utf-8") as file:
            config = json.load(file)

        if not isinstance(config, dict):
            raise ValueError("Policy configuration must be an object")

        rules = config.get("rules")

        if not isinstance(rules, list):
            raise ValueError("Policy configuration must contain a rules list")

        for rule in rules:
            required = {"id", "category", "severity", "phrases"}

            if not isinstance(rule, dict) or not required.issubset(rule):
                raise ValueError("Invalid policy rule structure")

            if not isinstance(rule["phrases"], list) or not rule["phrases"]:
                raise ValueError("Each rule must contain at least one phrase")

            if not all(
                isinstance(phrase, str) and phrase.strip()
                for phrase in rule["phrases"]
            ):
                raise ValueError("Policy phrases must be non-empty strings")

            if not isinstance(rule["id"], str) or not rule["id"].strip():
                raise ValueError("Policy rule ID must be non-empty")

            if not isinstance(rule["category"], str) or not rule["category"].strip():
                raise ValueError("Policy category must be non-empty")

            try:
                Severity(rule["severity"])
            except ValueError:
                raise ValueError(
                    f"Invalid severity in policy {rule['id']}"
                )

        return rules

    @staticmethod
    def _build_pattern(phrase):
        words = phrase.strip().split()
        escaped_words = [re.escape(word) for word in words]

        expression = r"\s+".join(escaped_words)

        return re.compile(
            rf"(?<!\w){expression}(?!\w)",
            re.IGNORECASE
        )

    def evaluate(self, turns: list[ConversationTurn]) -> list[Violation]:
        violations = []

        for turn in turns:

            # Only evaluate statements made by the voice agent.
            if turn.speaker != Speaker.AGENT:
                continue

            for rule in self.rules:

                for phrase in rule["phrases"]:
                    pattern = self._build_pattern(phrase)

                    for match in pattern.finditer(turn.text):
                        violations.append(
                            Violation(
                                rule_id=rule["id"],
                                category=rule["category"],
                                severity=Severity(rule["severity"]),
                                evidence=match.group(0)
                            )
                        )

        return violations
