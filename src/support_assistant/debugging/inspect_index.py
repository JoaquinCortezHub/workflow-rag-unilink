from __future__ import annotations

from ..config import load_settings
from ..vector_store import VectorStore


def main() -> None:
    settings = load_settings()
    store = VectorStore.load(settings.index_dir)

    print(f"Chunks: {len(store.chunks)}")
    print(f"Embedding dimensions: {store.dimensions}")
    print(f"Index directory: {settings.index_dir}")

    for chunk in store.chunks[:5]:
        preview = chunk.text[: settings.chunk_preview_chars].replace("\n", " ")
        print(f"\n- {chunk.id}")
        print(f"  Source: {chunk.source} ({chunk.file_type})")
        print(f"  Preview: {preview}")


if __name__ == "__main__":
    main()
