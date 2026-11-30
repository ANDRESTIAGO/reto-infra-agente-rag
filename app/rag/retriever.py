"""Recuperación: dada una pregunta, devuelve los k fragmentos más parecidos con su cita.

Uso de prueba:
    python -m app.rag.retriever "¿Qué es un SLO?"
"""
import sys
from dataclasses import dataclass

from app import config
from app.rag import embeddings, store


@dataclass
class Hit:
    score: float
    chunk_id: str
    doc_id: str
    page: int | None
    section: str | None
    citation: str      # "Título — p. 12" o "Título — § Sección"
    text: str
    url: str


def retrieve(question: str, k: int = config.RAG_TOP_K) -> list[Hit]:
    vector = embeddings.embed_query(question)
    hits = []
    for score, p in store.search(store.client(), vector, k):
        hits.append(Hit(score, p["chunk_id"], p["doc_id"], p.get("page"), p.get("section"),
                        f"{p['title']} — {p['locator']}", p["text"], p["url"]))
    return hits


def has_evidence(hits: list[Hit], min_score: float = config.RAG_MIN_SCORE) -> bool:
    """Guarda del RAG: si ni el mejor fragmento supera el umbral, no hay evidencia."""
    return bool(hits) and hits[0].score >= min_score


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "¿Qué es un SLO?"
    results = retrieve(question)
    print(f"Pregunta: {question}\nUmbral: {config.RAG_MIN_SCORE}  ->  evidencia: {has_evidence(results)}\n")
    for i, h in enumerate(results, start=1):
        print(f"{i}. [{h.score:.3f}] {h.citation}\n   {h.text[:200]}...\n")
