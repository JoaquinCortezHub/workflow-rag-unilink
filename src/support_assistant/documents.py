import json
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {".txt", ".md", ".json", ".pdf"}


@dataclass(frozen=True)
class Document:
    source: str
    file_type: str
    text: str


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\uFFFD", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def filter_documents(docs_dir: Path) -> list[Document]:
    if not docs_dir.exists():
        raise FileNotFoundError(f"Directorio no encontrado: {docs_dir}")

    documents: list[Document] = []
    for path in sorted(docs_dir.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        documents.append(load_document(path))
    if not documents:
        raise ValueError(f"No se encontraron documentos validos en {docs_dir}")
    return documents


def load_document(path: Path) -> Document:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        raw = path.read_text(encoding="utf-8", errors="replace")
    elif suffix == ".json":
        raw = _json_to_text(json.loads(path.read_text(encoding="utf-8")))
    elif suffix == ".pdf":
        raw = _pdf_to_text(path)
    else:
        raise ValueError(f"Tipo de archivo no valido: {path.suffix}")

    return Document(source=path.name, file_type=suffix.lstrip("."), text=clean_text(raw))


def _pdf_to_text(path: Path) -> str:
    reader = PdfReader(str(path))
    pages = []
    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        pages.append(f"Pagina {page_number}\n{page_text}")
    return "\n\n".join(pages)


def _json_to_text(value: Any) -> str:
    lines: list[str] = []
    _walk_json(value, lines)
    return "\n".join(lines)


def _walk_json(value: Any, lines: list[str], prefix: str = "") -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            label = str(key).replace("_", " ")
            if isinstance(item, (dict, list)):
                lines.append(f"{prefix}{label}:")
                _walk_json(item, lines, prefix=f"{prefix}  ")
            else:
                lines.append(f"{prefix}{label}: {item}")
    elif isinstance(value, list):
        for index, item in enumerate(value, start=1):
            if isinstance(item, (dict, list)):
                lines.append(f"{prefix}item {index}:")
                _walk_json(item, lines, prefix=f"{prefix}  ")
            else:
                lines.append(f"{prefix}- {item}")
    else:
        lines.append(f"{prefix}{value}")


def iter_paragraphs(text: str) -> Iterable[str]:
    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = paragraph.strip()
        if paragraph:
            yield paragraph
