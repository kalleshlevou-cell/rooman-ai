"""
parser.py
---------
Parses resumes (PDF, DOCX, TXT) and job description text files into plain strings.
"""

import re
from pathlib import Path


def parse_pdf(file_path: str) -> str:
    """Extract raw text from a PDF file using pdfminer.six."""
    from pdfminer.high_level import extract_text
    try:
        text = extract_text(file_path)
        return _clean(text)
    except Exception as e:
        raise RuntimeError(f"Failed to parse PDF '{file_path}': {e}")


def parse_docx(file_path: str) -> str:
    """Extract raw text from a DOCX file."""
    from docx import Document
    try:
        doc = Document(file_path)
        text = "\n".join(para.text for para in doc.paragraphs)
        return _clean(text)
    except Exception as e:
        raise RuntimeError(f"Failed to parse DOCX '{file_path}': {e}")


def parse_txt(file_path: str) -> str:
    """Read plain text file."""
    try:
        return _clean(Path(file_path).read_text(encoding="utf-8", errors="ignore"))
    except Exception as e:
        raise RuntimeError(f"Failed to read TXT '{file_path}': {e}")


def parse_resume(file_path: str) -> str:
    """
    Auto-detect file type and extract text.
    Supported: .pdf, .docx, .txt
    """
    path = Path(file_path)
    ext = path.suffix.lower()
    if ext == ".pdf":
        return parse_pdf(file_path)
    elif ext == ".docx":
        return parse_docx(file_path)
    elif ext == ".txt":
        return parse_txt(file_path)
    else:
        raise ValueError(f"Unsupported file type: '{ext}'. Use .pdf, .docx, or .txt")


def parse_job_description(file_path: str) -> str:
    """Parse a job description from a plain text or PDF/DOCX file."""
    return parse_resume(file_path)  # reuse same logic


def _clean(text: str) -> str:
    """Normalise whitespace and remove non-printable characters."""
    text = re.sub(r"[^\x20-\x7E\n]", " ", text)   # keep printable ASCII + newlines
    text = re.sub(r"\n{3,}", "\n\n", text)          # collapse excessive blank lines
    text = re.sub(r"[ \t]{2,}", " ", text)          # collapse internal spaces
    return text.strip()
