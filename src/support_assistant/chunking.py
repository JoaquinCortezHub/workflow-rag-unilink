import re
from dataclasses import dataclass
from .documents import Document, iter_paragraphs

@dataclass(frozen=True)
class Chunk:
    id: str
    source: str
    file_type: str
    text: str

def chunk_documents(
    documents: list[Document],
    max_chars: int = 900,
    overlap_chars: int = 150,
) -> list[Chunk]:
    chunks: list[Chunk] = []
    for document in documents:
        chunks.extend(
            chunk_document(
                document=document,
                max_chars=max_chars,
                overlap_chars=overlap_chars,
            )
        )
    return chunks

def chunk_document(
    document: Document,
    max_chars: int = 900,
    overlap_chars: int = 150,
) -> list[Chunk]:
    if max_chars <= 0:
        raise ValueError("max_chars debe ser mayor que cero")
    if overlap_chars < 0:
        raise ValueError("overlap_chars no puede ser negativo")
    if overlap_chars >= max_chars:
        raise ValueError("overlap_chars debe ser menor que max_chars")

    sections = _split_structural_sections(document.text)
    if len(sections) <= 1:
        sections = [document.text]

    chunks: list[Chunk] = []
    for section in sections:
        for piece in _split_by_size(section, max_chars, overlap_chars):
            chunks.append(_make_chunk(document, len(chunks), piece))
    return chunks


def _split_structural_sections(text: str) -> list[str]:
    sections: list[str] = []
    current: list[str] = []

    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if current and _is_section_heading(line):
            sections.append("\n".join(current).strip())
            current = [line]
        else:
            current.append(line)

    if current:
        sections.append("\n".join(current).strip())

    return [section for section in sections if section]


def _is_section_heading(line: str) -> bool:
    heading_patterns = [
        r"^#{1,6}\s+\S+",
        r"^\d+\.\d+\s+\S+",
        r"^item\s+\d+:$",
        r"^Error frecuente:",
        r"^Contacto de soporte tecnico$",
        r"^Contacto de soporte técnico$",
    ]
    return any(re.search(pattern, line, flags=re.IGNORECASE) for pattern in heading_patterns)


def _split_by_size(text: str, max_chars: int, overlap_chars: int) -> list[str]:
    if len(text) <= max_chars:
        return [text.strip()]

    pieces: list[str] = []
    current = ""

    for paragraph in iter_paragraphs(text):
        if len(paragraph) > max_chars:
            if current:
                pieces.append(current.strip())
                current = ""
            pieces.extend(_split_long_text(paragraph, max_chars, overlap_chars))
            continue

        candidate = f"{current}\n\n{paragraph}".strip() if current else paragraph
        if len(candidate) <= max_chars:
            current = candidate
            continue

        pieces.append(current.strip())
        overlap = current[-overlap_chars:].strip() if overlap_chars else ""
        current = f"{overlap}\n\n{paragraph}".strip() if overlap else paragraph

    if current:
        pieces.append(current.strip())

    return [piece for piece in pieces if piece]


def _split_long_text(text: str, max_chars: int, overlap_chars: int) -> list[str]:
    pieces: list[str] = []
    start = 0

    while start < len(text):
        end = min(start + max_chars, len(text))
        pieces.append(text[start:end].strip())
        if end == len(text):
            break
        start = end - overlap_chars

    return [piece for piece in pieces if piece]


def _make_chunk(document: Document, index: int, text: str) -> Chunk:
    safe_source = document.source.replace(" ", "_")
    return Chunk(
        id=f"{safe_source}::chunk-{index:04d}",
        source=document.source,
        file_type=document.file_type,
        text=text.strip(),
    )
