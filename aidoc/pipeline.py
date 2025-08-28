from dataclasses import dataclass
from typing import Dict, Any, List

from .config import settings
from .providers.ocr import OCRProvider, TesseractOCR
from .providers.ner import NERProvider, SpacyNER
from .storage.local import LocalStorage
from .validation.engine import ValidationEngine, ValidationIssue
from .validation.rules_basic import NonEmptyTextRule
from .providers.classifier import DocumentClassifier, KeywordClassifier
from .providers.tables import extract_tables_from_pdf
from .providers.relations import simple_relationships


def resolve_ocr_provider() -> OCRProvider:
    return TesseractOCR()


def resolve_ner_provider() -> NERProvider:
    return SpacyNER()


def resolve_storage_root():
    return LocalStorage(settings.local_storage_root)


@dataclass
class PipelineResult:
    text: str
    entities: Any
    metadata: Dict[str, Any]
    issues: List[ValidationIssue]
    classification: Dict[str, Any]
    tables: List[Dict[str, Any]]
    relations: List[Dict[str, Any]]


class Pipeline:
    def __init__(self) -> None:
        self.ocr = resolve_ocr_provider()
        self.ner = resolve_ner_provider()
        self.storage = resolve_storage_root()
        self.validator = ValidationEngine([NonEmptyTextRule()])
        self.classifier: DocumentClassifier = KeywordClassifier()

    def process_file(self, stored_path: str, language: str = "en") -> PipelineResult:
        ocr_result = self.ocr.recognize(stored_path, language=language)
        text = ocr_result.get("text", "")
        entities = self.ner.extract(text, language=language)
        classification = self.classifier.predict(text)
        tables = extract_tables_from_pdf(stored_path)
        relations = simple_relationships(text, entities)
        issues = self.validator.run(text, entities, {"ocr": {"engine": ocr_result.get("engine")}})
        return PipelineResult(
            text=text,
            entities=entities,
            metadata={"ocr": {"engine": ocr_result.get("engine")}},
            issues=issues,
            classification=classification,
            tables=tables,
            relations=relations,
        )


