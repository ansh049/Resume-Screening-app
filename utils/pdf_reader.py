import os

import pdfplumber
import PyPDF2
import docx


def extract_text_from_pdf(path):
    """Extract text from a PDF, preferring pdfplumber and falling back to PyPDF2."""
    text_parts = []
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        text = "\n".join(text_parts).strip()
        if text:
            return text
    except Exception:
        pass

    # Fallback: PyPDF2 (handles some PDFs pdfplumber struggles with)
    text_parts = []
    with open(path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts).strip()


def extract_text_from_docx(path):
    document = docx.Document(path)
    paragraphs = [p.text for p in document.paragraphs if p.text.strip()]

    # Also pull text out of any tables (skills/experience are sometimes tabular)
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    paragraphs.append(cell.text)

    return "\n".join(paragraphs).strip()


def extract_text_from_txt(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read().strip()


def extract_text(path):
    """Dispatch to the right extractor based on file extension."""
    ext = os.path.splitext(path)[1].lower().lstrip(".")

    if ext == "pdf":
        return extract_text_from_pdf(path)
    if ext in ("docx", "doc"):
        return extract_text_from_docx(path)
    if ext == "txt":
        return extract_text_from_txt(path)

    raise ValueError(f"Unsupported file extension: .{ext}")
