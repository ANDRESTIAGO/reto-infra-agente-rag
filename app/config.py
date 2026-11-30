"""Configuración central. Lee .env (si existe) y aplica valores por defecto."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def _int(name: str, default: int) -> int:
    value = os.getenv(name, "").strip()
    return int(value) if value else default


# Rutas
DATA_DIR = ROOT / "data"
CORPUS_DIR = DATA_DIR / "corpus"
INDEX_DIR = DATA_DIR / "index"          # artefactos generados (ignorado por Git)
CHUNKS_FILE = INDEX_DIR / "chunks.jsonl"

# Embeddings y fragmentación (decisiones 7 y 9 de la bitácora)
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "intfloat/multilingual-e5-small")
EMBEDDING_MAX_TOKENS = 512              # límite del modelo e5-small
CHUNK_TOKENS = _int("CHUNK_TOKENS", 400)
CHUNK_OVERLAP = _int("CHUNK_OVERLAP", 60)
RAG_TOP_K = _int("RAG_TOP_K", 4)
