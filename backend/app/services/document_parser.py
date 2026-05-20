"""Document parsing utilities. Supports MD, PDF, DOCX."""

import os


def parse_document(file_path: str, file_type: str) -> str:
    """Parse a document file and return plain text content.

    Args:
        file_path: Path to the document file.
        file_type: One of 'md', 'pdf', 'docx'.

    Returns:
        Extracted text content.
    """
    if file_type == "md":
        return _parse_markdown(file_path)
    elif file_type == "pdf":
        return _parse_pdf(file_path)
    elif file_type == "docx":
        return _parse_docx(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_type}")


def _parse_markdown(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _parse_pdf(file_path: str) -> str:
    try:
        from pypdf import PdfReader
    except ImportError:
        raise ImportError("pypdf is required for PDF parsing. Install with: pip install pypdf")

    reader = PdfReader(file_path)
    texts = []
    for page in reader.pages:
        text = page.extract_text()
        if text:
            texts.append(text)
    return "\n\n".join(texts)


def _parse_docx(file_path: str) -> str:
    try:
        from docx import Document as DocxDocument
    except ImportError:
        raise ImportError("python-docx is required for DOCX parsing. Install with: pip install python-docx")

    doc = DocxDocument(file_path)
    texts = []
    for para in doc.paragraphs:
        if para.text.strip():
            texts.append(para.text)
    return "\n\n".join(texts)


def get_file_type(filename: str) -> str:
    """Extract file extension and normalize."""
    ext = os.path.splitext(filename)[1].lower().lstrip(".")
    # Normalize
    if ext in ("markdown", "mdown", "mkd"):
        ext = "md"
    elif ext == "doc":
        ext = "docx"
    return ext


def is_supported_file(filename: str) -> bool:
    """Check if the file type is supported."""
    return get_file_type(filename) in ("md", "pdf", "docx")
