from dataclasses import asdict
from .config import Settings
from .embeddings import OpenAIEmbeddingClient
from .vector_store import SearchResult, VectorStore

class Retriever:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.store = VectorStore.load(settings.index_dir)
        self.embedder = OpenAIEmbeddingClient(
            api_key=settings.openai_api_key,
            model=settings.embedding_model,
            batch_size=settings.embedding_batch_size,
        )

    def search(self, question: str) -> list[SearchResult]:
        question = question.strip()
        if not question:
            return []

        query_vector = self.embedder.embed_texts([question])
        return self.store.search(
            query_vector=query_vector,
            top_k=self.settings.top_k,
            min_score=self.settings.min_score,
        )


def result_to_payload(result: SearchResult) -> dict:
    payload = asdict(result.chunk)
    payload["score"] = round(result.score, 4)
    return payload
