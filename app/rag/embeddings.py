"""Embeddings con intfloat/multilingual-e5-small.

El modelo e5 exige prefijos: "query: " para preguntas y "passage: " para
fragmentos del corpus. Los vectores se normalizan, así el producto punto
equivale a la similitud coseno.
"""
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from app.config import EMBEDDING_MODEL


@lru_cache(maxsize=1)
def _model() -> SentenceTransformer:
    return SentenceTransformer(EMBEDDING_MODEL, device="cpu")


def dimension() -> int:
    return _model().get_embedding_dimension()


def embed_passages(texts: list[str], batch_size: int = 32) -> list[list[float]]:
    vectors = _model().encode([f"passage: {t}" for t in texts], batch_size=batch_size,
                              normalize_embeddings=True, show_progress_bar=True)
    return vectors.tolist()


def embed_query(text: str) -> list[float]:
    return _model().encode(f"query: {text}", normalize_embeddings=True).tolist()


def embed_queries(texts: list[str], batch_size: int = 32) -> list[list[float]]:
    """Varias preguntas a la vez (selector por similitud y revisión de fuga del banco)."""
    vectors = _model().encode([f"query: {t}" for t in texts], batch_size=batch_size,
                              normalize_embeddings=True, show_progress_bar=False)
    return vectors.tolist()
