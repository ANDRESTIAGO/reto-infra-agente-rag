"""Ingesta del corpus: extrae, fragmenta y guarda data/index/chunks.jsonl.

Uso (desde la raíz del repositorio):
    python -m app.rag.ingest
"""
import json
import statistics
import sys
from pathlib import Path

from app import config
from app.rag.chunking import chunk_units
from app.rag.extract import extract
from app.rag.tokenizer import token_offsets


def load_documents() -> list[tuple[dict, Path]]:
    """Fuentes del manifiesto que existen en disco (incluye las no versionadas)."""
    sources = json.loads((config.DATA_DIR / "sources.json").read_text(encoding="utf-8"))
    lock = json.loads((config.DATA_DIR / "sources.lock.json").read_text(encoding="utf-8"))
    docs = []
    for meta in sources:
        info = lock.get(meta["id"])
        path = config.ROOT / info["path"] if info else None
        if path and path.exists():
            docs.append((meta, path))
        else:
            print(f"AVISO: {meta['id']} no está descargado; ejecuta scripts/download_corpus.py")
    return docs


def main() -> int:
    config.INDEX_DIR.mkdir(parents=True, exist_ok=True)
    all_chunks, rows = [], []
    for meta, path in load_documents():
        units = extract(path, meta)
        chunks = chunk_units(units, token_offsets, config.CHUNK_TOKENS, config.CHUNK_OVERLAP)
        all_chunks.extend(chunks)
        sizes = [c.n_tokens for c in chunks] or [0]
        rows.append((meta["id"], len(units), len(chunks), round(statistics.mean(sizes)), max(sizes)))

    with config.CHUNKS_FILE.open("w", encoding="utf-8", newline="\n") as fh:
        for chunk in all_chunks:
            fh.write(json.dumps(chunk.to_dict(), ensure_ascii=False) + "\n")

    print(f"{'documento':<22}{'unidades':>9}{'fragm.':>8}{'tok. prom':>10}{'tok. máx':>9}")
    for doc_id, n_units, n_chunks, avg, mx in rows:
        print(f"{doc_id:<22}{n_units:>9}{n_chunks:>8}{avg:>10}{mx:>9}")
    biggest = max((c.n_tokens for c in all_chunks), default=0)
    print(f"\nTOTAL: {len(all_chunks)} fragmentos -> {config.CHUNKS_FILE.relative_to(config.ROOT)}")
    print(f"Fragmento más largo: {biggest} tokens (límite del modelo: {config.EMBEDDING_MAX_TOKENS})")
    return 0 if biggest < config.EMBEDDING_MAX_TOKENS else 1


if __name__ == "__main__":
    sys.exit(main())
