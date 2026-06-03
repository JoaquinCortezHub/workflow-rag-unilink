from pathlib import Path

import numpy as np

from support_assistant.chunking import Chunk
from support_assistant.embeddings import normalize_vectors
from support_assistant.vector_store import VectorStore


def test_normalize_vectors_returns_unit_length_rows() -> None:
    vectors = normalize_vectors(np.array([[3.0, 4.0], [5.0, 12.0]], dtype="float32"))

    assert np.allclose(np.linalg.norm(vectors, axis=1), 1.0)


def test_vector_store_saves_and_loads_vectors_and_chunks(tmp_path: Path) -> None:
    chunks = [
        Chunk(id="doc.txt::chunk-0000", source="doc.txt", file_type="txt", text="contenido"),
    ]
    vectors = normalize_vectors(np.array([[1.0, 2.0, 3.0]], dtype="float32"))

    store = VectorStore.from_chunks(vectors=vectors, chunks=chunks)
    store.save(tmp_path)
    loaded = VectorStore.load(tmp_path)

    assert loaded.dimensions == 3
    assert loaded.chunks == chunks
    assert np.allclose(loaded.vectors, vectors)
