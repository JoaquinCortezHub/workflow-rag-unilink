from __future__ import annotations

from ..chunking import chunk_documents
from ..config import load_settings
from ..documents import filter_documents


def main() -> None:
    settings = load_settings()
    documents = filter_documents(settings.docs_dir)
    chunks = chunk_documents(
        documents,
        max_chars=settings.chunk_max_chars,
        overlap_chars=settings.chunk_overlap_chars,
    )

    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")
    print(f"Max chars: {settings.chunk_max_chars}")
    print(f"Overlap chars: {settings.chunk_overlap_chars}")

    for chunk in chunks[:8]:
        is_truncated = len(chunk.text) > settings.chunk_preview_chars
        preview = chunk.text[: settings.chunk_preview_chars].replace("\n", " ")
        if is_truncated:
            preview = f"{preview}..."
        print(f"\n- {chunk.id}")
        print(f"  Source: {chunk.source} ({chunk.file_type})")
        print(f"  Size: {len(chunk.text)} chars")
        print(f"  Preview: {preview}")


if __name__ == "__main__":
    main()
