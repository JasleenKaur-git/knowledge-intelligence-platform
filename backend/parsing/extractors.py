
"""Extract text and basic metadata from supported document formats."""

from io import BytesIO
from pathlib import Path

import markdown
from bs4 import BeautifulSoup
from docx import Document
from pypdf import PdfReader


SUPPORTED_FORMATS = {".pdf", ".docx", ".txt", ".md", ".html", ".htm"}


def parse_document(file_bytes: bytes, file_name: str) -> dict:
    """Extract text and metadata from an uploaded document."""

    extension = Path(file_name).suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported file format: {extension}")

    page_count = None

    if extension == ".pdf":
        reader = PdfReader(BytesIO(file_bytes))
        page_count = len(reader.pages)
        text = "\n".join(
            page.extract_text() or "" for page in reader.pages
        )

    elif extension == ".docx":
        document = Document(BytesIO(file_bytes))

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        # Include table content instead of silently discarding it.
        tables = [
            "\n".join(
                " | ".join(cell.text for cell in row.cells)
                for row in table.rows
            )
            for table in document.tables
        ]

        text = "\n".join(paragraphs + tables)

    elif extension == ".txt":
        text = file_bytes.decode("utf-8-sig")

    elif extension == ".md":
        html = markdown.markdown(
            file_bytes.decode("utf-8-sig"),
            extensions=["tables", "fenced_code"],
        )
        text = BeautifulSoup(html, "html.parser").get_text(
            separator="\n",
            strip=True,
        )

    else:
        soup = BeautifulSoup(file_bytes, "html.parser")

        for element in soup(["script", "style"]):
            element.decompose()

        text = soup.get_text(separator="\n", strip=True)

    if not text.strip():
        raise ValueError("No extractable text found in the document.")

    return {
        "text": text.strip(),
        "metadata": {
            "file_name": Path(file_name).name,
            "file_type": extension.lstrip("."),
            "page_count": page_count,
        },
    }
