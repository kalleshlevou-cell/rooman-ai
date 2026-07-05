"""PDF extraction utilities.

Uses pdfminer.six `extract_text` to pull text from PDF files.
Provides a small wrapper that handles errors and returns a string.
"""
from pathlib import Path
from typing import Optional

def extract_text_from_pdf(pdf_path: str) -> Optional[str]:
    """Extract text from a PDF file. Returns None on failure."""
    try:
        from pdfminer.high_level import extract_text
    except Exception:
        return None

    p = Path(pdf_path)
    if not p.exists():
        return None

    try:
        text = extract_text(str(p))
        if text:
            return text
        return ""
    except Exception:
        return None


def extract_text_from_docx(docx_path: str) -> Optional[str]:
    """Extract text from a .docx file using python-docx. Returns None on failure."""
    try:
        from docx import Document
    except Exception:
        return None

    p = Path(docx_path)
    if not p.exists():
        return None

    try:
        doc = Document(str(p))
        parts = []
        for para in doc.paragraphs:
            parts.append(para.text)
        return "\n\n".join(parts)
    except Exception:
        return None
