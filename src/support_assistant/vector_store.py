import json
from dataclasses import asdict
from pathlib import Path

import numpy as np

from .chunking import Chunk


class SearchResult:
    def __init__(self, chunk: Chunk, score: float) -> None:
        self.chunk = chunk
        self.score = score


class VectorStore:
    def __init__(self, vectors: np.ndarray, chunks: list[Chunk]) -> None:
        if len(vectors) != len(chunks):
            raise ValueError("vectores y chunks deben tener la misma longitud")
        self.vectors = vectors.astype("float32")
        self.chunks = chunks

    @classmethod
    def from_chunks(cls, vectors: np.ndarray, chunks: list[Chunk]) -> "VectorStore":
        return cls(vectors=vectors, chunks=chunks)

    @classmethod
    def load(cls, index_dir: Path) -> "VectorStore":
        vectors_path = index_dir / "embeddings.npy"
        chunks_path = index_dir / "chunks.json"
        if not vectors_path.exists() or not chunks_path.exists():
            raise FileNotFoundError(f"Archivos de indice no encontrados en {index_dir}.")

        vectors = np.load(vectors_path)
        raw_chunks = json.loads(chunks_path.read_text(encoding="utf-8"))
        chunks = [Chunk(**item) for item in raw_chunks]
        return cls(vectors=vectors, chunks=chunks)

    def save(self, index_dir: Path) -> None:
        index_dir.mkdir(parents=True, exist_ok=True)
        np.save(index_dir / "embeddings.npy", self.vectors)
        (index_dir / "chunks.json").write_text(json.dumps([asdict(chunk) for chunk in self.chunks], ensure_ascii=False, indent=2), encoding="utf-8")

    def search(self, query_vector: np.ndarray, top_k: int, min_score: float = 0.0) -> list[SearchResult]:
        if top_k <= 0:
            raise ValueError("top_k debe ser mayor que cero")
        if not len(self.chunks):
            return []

        query = query_vector.astype("float32")
        if query.ndim == 2:
            query = query[0]

        scores = self.vectors @ query
        ranked_indexes = np.argsort(scores)[::-1][:top_k]

        results: list[SearchResult] = []
        for index in ranked_indexes:
            score = float(scores[int(index)])
            if score >= min_score:
                results.append(SearchResult(chunk=self.chunks[int(index)], score=score))
        return results

    @property
    def dimensions(self) -> int:
        if self.vectors.ndim != 2:
            return 0
        return int(self.vectors.shape[1])
