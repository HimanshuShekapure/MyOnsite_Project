from abc import ABC, abstractmethod
from typing import Dict, Any, List
import os

from PIL import Image
import io
import fitz  # PyMuPDF
import pytesseract

from aidoc.config import settings


class OCRResult(Dict[str, Any]):
    pass


class OCRProvider(ABC):
    @abstractmethod
    def recognize(self, file_path: str, language: str = "eng") -> OCRResult:
        ...


class TesseractOCR(OCRProvider):
    def __init__(self) -> None:
        if settings.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd

    def _ocr_image(self, pil_img: Image.Image, lang: str) -> Dict[str, Any]:
        text = pytesseract.image_to_string(pil_img, lang=lang)
        # Basic blocks using TSV
        tsv = pytesseract.image_to_data(pil_img, lang=lang, output_type=pytesseract.Output.DICT)
        blocks: List[Dict[str, Any]] = []
        for i in range(len(tsv["text"])):
            if int(tsv["conf"][i]) > -1 and tsv["text"][i].strip():
                blocks.append(
                    {
                        "text": tsv["text"][i],
                        "conf": tsv["conf"][i],
                        "bbox": [tsv["left"][i], tsv["top"][i], tsv["width"][i], tsv["height"][i]],
                    }
                )
        return {"text": text, "blocks": blocks}

    def recognize(self, file_path: str, language: str = "eng") -> OCRResult:
        try:
            ext = os.path.splitext(file_path)[1].lower()
            collected_text: List[str] = []
            collected_blocks: List[Dict[str, Any]] = []

            if ext in {".pdf"}:
                doc = fitz.open(file_path)
                # First try embedded text
                for page in doc:
                    txt = page.get_text("text")
                    if txt:
                        collected_text.append(txt)
                if not any(collected_text):
                    # Fallback: render pages and OCR
                    for page in doc:
                        pix = page.get_pixmap(dpi=200)
                        img = Image.open(io.BytesIO(pix.tobytes("png")))
                        res = self._ocr_image(img, language)
                        collected_text.append(res["text"]) 
                        collected_blocks.extend(res["blocks"]) 
                doc.close()
            else:
                # Treat as image
                img = Image.open(file_path)
                res = self._ocr_image(img, language)
                collected_text.append(res["text"]) 
                collected_blocks.extend(res["blocks"]) 

            return OCRResult(
                {
                    "text": "\n".join(t for t in collected_text if t is not None),
                    "blocks": collected_blocks,
                    "language": language,
                    "engine": "tesseract",
                    "file_path": file_path,
                }
            )
        except Exception:
            # Safe fallback
            return OCRResult(
                {
                    "text": "",
                    "blocks": [],
                    "language": language,
                    "engine": "tesseract",
                    "file_path": file_path,
                }
            )


