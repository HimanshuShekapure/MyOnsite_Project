from typing import Any, Dict, List
import os
import pdfplumber


Table = Dict[str, Any]


def extract_tables_from_pdf(file_path: str) -> List[Table]:
    if not file_path.lower().endswith(".pdf"):
        return []
    tables: List[Table] = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for page_idx, page in enumerate(pdf.pages):
                page_tables = page.extract_tables() or []
                for tbl in page_tables:
                    tables.append({
                        "page": page_idx + 1,
                        "rows": tbl,
                    })
    except Exception:
        return []
    return tables


