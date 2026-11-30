"""Acceso a Qdrant: crear la colección, cargar fragmentos y buscar."""
import uuid

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from app.config import QDRANT_COLLECTION, QDRANT_URL


def client() -> QdrantClient:
    return QdrantClient(url=QDRANT_URL)


def point_id(chunk_id: str) -> str:
    """Qdrant pide IDs numéricos o UUID: derivamos un UUID estable del chunk_id."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, chunk_id))


def recreate_collection(qc: QdrantClient, dim: int) -> None:
    if qc.collection_exists(QDRANT_COLLECTION):
        qc.delete_collection(QDRANT_COLLECTION)
    qc.create_collection(QDRANT_COLLECTION, vectors_config=VectorParams(size=dim, distance=Distance.COSINE))


def upsert_chunks(qc: QdrantClient, chunks: list[dict], vectors: list[list[float]], batch: int = 256) -> None:
    points = [PointStruct(id=point_id(c["chunk_id"]), vector=v, payload=c) for c, v in zip(chunks, vectors)]
    for i in range(0, len(points), batch):
        qc.upsert(QDRANT_COLLECTION, points=points[i:i + batch], wait=True)


def search(qc: QdrantClient, vector: list[float], k: int) -> list[tuple[float, dict]]:
    """Devuelve [(puntaje, payload), ...] ordenados de mayor a menor similitud."""
    result = qc.query_points(QDRANT_COLLECTION, query=vector, limit=k, with_payload=True)
    return [(p.score, p.payload) for p in result.points]
