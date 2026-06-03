from typing import Protocol

import numpy as np
from openai import OpenAI


class EmbeddingClient(Protocol):
    def embed_texts(self, texts: list[str]) -> np.ndarray:
        ...


class OpenAIEmbeddingClient:
    def __init__(self, api_key: str, model: str, batch_size: int = 64) -> None:
        if not api_key:
            raise ValueError("OPENAI_API_KEY es necesario para generar embeddings")
        if batch_size <= 0:
            raise ValueError("batch_size debe ser mayor que cero")
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.batch_size = batch_size

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.empty((0, 0), dtype="float32")
        vectors: list[list[float]] = []
        for start in range(0, len(texts), self.batch_size):
            batch = texts[start : start + self.batch_size]
            response = self.client.embeddings.create(model=self.model, input=batch)
            vectors.extend(item.embedding for item in response.data)
        return normalize_vectors(np.array(vectors, dtype="float32"))


def normalize_vectors(vectors: np.ndarray) -> np.ndarray:
    if vectors.size == 0:
        return vectors.astype("float32")
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return (vectors / norms).astype("float32")
