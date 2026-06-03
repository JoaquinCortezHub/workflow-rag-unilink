from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError: 
    def load_dotenv() -> bool:
        return False


@dataclass(frozen=True)
class Settings:
    docs_dir: Path
    index_dir: Path
    chunk_max_chars: int
    chunk_overlap_chars: int
    chunk_preview_chars: int
    openai_api_key: str
    embedding_model: str
    embedding_batch_size: int
    top_k: int
    min_score: float


def load_settings() -> Settings:
    load_dotenv()
    return Settings(
        docs_dir=Path(os.getenv("DOCS_DIR", "docs")),
        index_dir=Path(os.getenv("INDEX_DIR", "data")),
        chunk_max_chars=int(os.getenv("CHUNK_MAX_CHARS", "900")),
        chunk_overlap_chars=int(os.getenv("CHUNK_OVERLAP_CHARS", "150")),
        chunk_preview_chars=int(os.getenv("CHUNK_PREVIEW_CHARS", "700")),
        openai_api_key=os.getenv("OPENAI_API_KEY", ""),
        embedding_model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
        embedding_batch_size=int(os.getenv("EMBEDDING_BATCH_SIZE", "64")),
        top_k=int(os.getenv("TOP_K", "4")),
        min_score=float(os.getenv("MIN_SCORE", "0.50")),
    )
