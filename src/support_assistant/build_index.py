from __future__ import annotations

from .chunking import chunk_documents
from .config import load_settings
from .documents import filter_documents
from .embeddings import OpenAIEmbeddingClient
from .vector_store import VectorStore


def main() -> None:
    settings = load_settings()
    documents = filter_documents(settings.docs_dir)
    chunks = chunk_documents(
        documents,
        max_chars=settings.chunk_max_chars,
        overlap_chars=settings.chunk_overlap_chars,
    )

    embedder = OpenAIEmbeddingClient(
        api_key=settings.openai_api_key,
        model=settings.embedding_model,
        batch_size=settings.embedding_batch_size,
    )
    vectors = embedder.embed_texts([chunk.text for chunk in chunks])

    store = VectorStore.from_chunks(vectors=vectors, chunks=chunks)
    store.save(settings.index_dir)

    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")
    print(f"Embedding dimensions: {store.dimensions}")
    print(f"Index directory: {settings.index_dir}")


if __name__ == "__main__":
    main()
