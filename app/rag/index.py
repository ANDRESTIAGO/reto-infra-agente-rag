"""Calcula los embeddings de data/index/chunks.jsonl y los carga en Qdrant.

Uso (desde la raíz del repositorio, con Qdrant levantado):
    python -m app.rag.index
"""
import json
import sys
import time

from app import config
from app.rag import embeddings, store


def main() -> int:
    if not config.CHUNKS_FILE.exists():
        print("No existe data/index/chunks.jsonl: ejecuta antes `python -m app.rag.ingest`")
        return 1
    chunks = [json.loads(line) for line in config.CHUNKS_FILE.open(encoding="utf-8")]

    t0 = time.time()
    vectors = embeddings.embed_passages([c["text"] for c in chunks])
    t_embed = time.time() - t0

    qc = store.client()
    store.recreate_collection(qc, embeddings.dimension())   # índice limpio y reproducible
    store.upsert_chunks(qc, chunks, vectors)
    total = qc.count(config.QDRANT_COLLECTION, exact=True).count

    print(f"Embeddings: {len(vectors)} en {t_embed:.0f} s ({len(vectors) / t_embed:.1f} fragm./s)")
    print(f"Colección '{config.QDRANT_COLLECTION}' en {config.QDRANT_URL}: {total} puntos")
    return 0 if total == len(chunks) else 1


if __name__ == "__main__":
    sys.exit(main())
