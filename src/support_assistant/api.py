from functools import lru_cache
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .config import load_settings
from .retrieval import Retriever, result_to_payload

class SearchRequest(BaseModel):
    question: str = Field(default="", description="Pregunta de soporte del usuario")

class SearchResponse(BaseModel):
    question: str
    results: list[dict]

app = FastAPI(title="API de Búsqueda de Soporte", version="0.1.0")

@lru_cache(maxsize=1)
def get_retriever() -> Retriever:
    return Retriever(load_settings())

@app.get("/health")
def health() -> dict:
    return {"status": "ok"}

@app.post("/search", response_model=SearchResponse)
def search(payload: SearchRequest) -> SearchResponse:
    question = payload.question.strip()
    if not question:
        return SearchResponse(question=payload.question, results=[])

    try:
        results = get_retriever().search(question)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc # error de índice
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc # error de parametros
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Busqueda fallida: {exc}") from exc # error externo o general

    return SearchResponse(question=question, results=[result_to_payload(result) for result in results])
