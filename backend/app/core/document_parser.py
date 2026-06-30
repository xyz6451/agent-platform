"""Parse uploaded documents into plain text for chunking."""
from pathlib import Path
from io import BytesIO


class DocumentParser:
    SUPPORTED = {".pdf", ".docx", ".txt", ".md", ".csv", ".json"}

    @staticmethod
    def parse(file_bytes: bytes, filename: str) -> str:
        ext = Path(filename).suffix.lower()
        if ext not in DocumentParser.SUPPORTED:
            raise ValueError(f"Unsupported file type: {ext}")

        match ext:
            case ".pdf":
                return DocumentParser._parse_pdf(file_bytes)
            case ".docx":
                return DocumentParser._parse_docx(file_bytes)
            case ".txt" | ".md" | ".csv" | ".json":
                return file_bytes.decode("utf-8", errors="replace")
            case _:
                raise ValueError(f"Unsupported: {ext}")

    @staticmethod
    def _parse_pdf(file_bytes: bytes) -> str:
        from pypdf import PdfReader
        reader = PdfReader(BytesIO(file_bytes))
        texts = []
        for page in reader.pages:
            t = page.extract_text()
            if t:
                texts.append(t)
        return "\n\n".join(texts)

    @staticmethod
    def _parse_docx(file_bytes: bytes) -> str:
        from docx import Document
        doc = Document(BytesIO(file_bytes))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
    """Split text into overlapping chunks for embedding."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap
    return chunks
