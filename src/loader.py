from pathlib import Path

from docling.document_converter import DocumentConverter


def load_pdf(path: str):
    pdf_path = Path(path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError(f"Only PDF files are supported: {pdf_path}")

    converter = DocumentConverter()

    result = converter.convert(pdf_path)

    return result.document