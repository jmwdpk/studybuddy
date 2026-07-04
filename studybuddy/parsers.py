"""File parsers: extract plain text from uploaded note files."""

from __future__ import annotations




def extract_text(uploaded) -> str | None:
    """Extract text from a Streamlit UploadedFile (.txt, .md, .pdf, .docx)."""
    name = (uploaded.name or "").lower()
    if name.endswith((".txt", ".md")):
        return uploaded.read().decode("utf-8", errors="ignore")
    if name.endswith(".pdf"):
        return _extract_pdf(uploaded)
    if name.endswith(".docx"):
        return _extract_docx(uploaded)
    return None


def _extract_pdf(uploaded) -> str:
    from pypdf import PdfReader
    reader = PdfReader(uploaded)
    return "\n".join((p.extract_text() or "") for p in reader.pages)


def _extract_docx(uploaded) -> str:
    import docx
    doc = docx.Document(uploaded)
    return "\n".join(p.text for p in doc.paragraphs)
