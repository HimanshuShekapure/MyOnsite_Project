from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class ValidationIssue:
    code: str
    message: str
    severity: str = "error"  # error|warning|info
    context: Dict[str, Any] | None = None


class ValidationRule(ABC):
    @abstractmethod
    def name(self) -> str:
        ...

    @abstractmethod
    def validate(self, text: str, entities: Any, metadata: Dict[str, Any]) -> List[ValidationIssue]:
        ...


class ValidationEngine:
    def __init__(self, rules: List[ValidationRule] | None = None) -> None:
        self.rules: List[ValidationRule] = rules or []

    def add_rule(self, rule: ValidationRule) -> None:
        self.rules.append(rule)

    def run(self, text: str, entities: Any, metadata: Dict[str, Any]) -> List[ValidationIssue]:
        issues: List[ValidationIssue] = []
        for rule in self.rules:
            issues.extend(rule.validate(text, entities, metadata))
        return issues


