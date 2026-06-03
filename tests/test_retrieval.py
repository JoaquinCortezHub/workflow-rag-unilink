import numpy as np

from support_assistant.chunking import Chunk
from support_assistant.embeddings import normalize_vectors
from support_assistant.vector_store import VectorStore


def test_vector_store_search_returns_chunks_ranked_by_score() -> None:
    chunks = [
        Chunk(id="a::chunk-0000", source="a.txt", file_type="txt", text="base de datos"),
        Chunk(id="b::chunk-0000", source="b.txt", file_type="txt", text="credenciales"),
    ]
    vectors = normalize_vectors(np.array([[1.0, 0.0], [0.0, 1.0]], dtype="float32"))
    query = normalize_vectors(np.array([[0.9, 0.1]], dtype="float32"))
    store = VectorStore.from_chunks(vectors=vectors, chunks=chunks)

    results = store.search(query_vector=query, top_k=2, min_score=0.0)

    assert results[0].chunk.id == "a::chunk-0000"
    assert results[0].score > results[1].score


def test_vector_store_search_filters_by_min_score() -> None:
    chunks = [
        Chunk(id="a::chunk-0000", source="a.txt", file_type="txt", text="base de datos"),
    ]
    vectors = normalize_vectors(np.array([[1.0, 0.0]], dtype="float32"))
    query = normalize_vectors(np.array([[0.0, 1.0]], dtype="float32"))
    store = VectorStore.from_chunks(vectors=vectors, chunks=chunks)

    results = store.search(query_vector=query, top_k=1, min_score=0.5)

    assert results == []
