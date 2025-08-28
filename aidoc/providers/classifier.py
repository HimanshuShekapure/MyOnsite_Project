from abc import ABC, abstractmethod
from typing import Dict, Any


class ClassificationResult(Dict[str, Any]):
    pass


class DocumentClassifier(ABC):
    @abstractmethod
    def predict(self, text: str) -> ClassificationResult:
        ...


class KeywordClassifier(DocumentClassifier):
    """Very simple keyword-based classifier; replace with ML later."""

    LABELS = {
        "invoice": ["invoice", "amount due", "bill to"],
        "receipt": ["receipt", "total", "store"],
        "report": ["report", "executive summary", "introduction"],
        "email": ["from:", "subject:", "to:"],
        "form": ["form", "signature", "date"],
    }

    def predict(self, text: str) -> ClassificationResult:
        t = (text or "").lower()
        best_label = "unknown"
        best_hits = 0
        for label, keys in self.LABELS.items():
            hits = sum(1 for k in keys if k in t)
            if hits > best_hits:
                best_label, best_hits = label, hits
        confidence = min(0.95, 0.3 + 0.2 * best_hits)
        return ClassificationResult({"label": best_label, "confidence": confidence, "hits": best_hits})


