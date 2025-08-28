from typing import Any, Dict, List

from .engine import ValidationRule, ValidationIssue


class NonEmptyTextRule(ValidationRule):
    def name(self) -> str:
        return "non_empty_text"

    def validate(self, text: str, entities: Any, metadata: Dict[str, Any]) -> List[ValidationIssue]:
        if not text or not text.strip():
            return [
                ValidationIssue(
                    code="TEXT_EMPTY",
                    message="OCR produced empty text",
                    severity="warning",
                    context={"engine": metadata.get("ocr", {}).get("engine")},
                )
            ]
        return []


