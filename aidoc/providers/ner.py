from abc import ABC, abstractmethod
from typing import Dict, Any, List
import re
import importlib

from aidoc.config import settings


Entity = Dict[str, Any]


class NERProvider(ABC):
    @abstractmethod
    def extract(self, text: str, language: str = "en") -> List[Entity]:
        ...


class SpacyNER(NERProvider):
    _nlp = None

    def _ensure_model(self):
        if SpacyNER._nlp is not None:
            return
        import spacy
        try:
            SpacyNER._nlp = spacy.load(settings.spacy_model)
        except Exception:
            # Fallback to blank model
            SpacyNER._nlp = spacy.blank(language)

    def _regex_fallback(self, text: str) -> List[Entity]:
        entities: List[Entity] = []
        email_pattern = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        phone_pattern = re.compile(r"\+?\d[\d\s().-]{7,}\d")
        for m in email_pattern.finditer(text or ""):
            entities.append({"text": m.group(0), "label": "EMAIL", "start": m.start(), "end": m.end()})
        for m in phone_pattern.finditer(text or ""):
            entities.append({"text": m.group(0), "label": "PHONE", "start": m.start(), "end": m.end()})
        return entities

    def extract(self, text: str, language: str = "en") -> List[Entity]:
        self._ensure_model()
        ents: List[Entity] = []
        try:
            doc = self._nlp(text or "")
            for e in doc.ents:
                ents.append({"text": e.text, "label": e.label_, "start": e.start_char, "end": e.end_char})
        except Exception:
            pass
        if not ents:
            ents = self._regex_fallback(text or "")
        return ents


