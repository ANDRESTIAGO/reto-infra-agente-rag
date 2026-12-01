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

# Base vectorial (decisión 8)
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "corpus")

# Umbral de relevancia: si el mejor fragmento puntúa por debajo, no hay evidencia.
# Calibrado con eval/dev/calibration_queries.json (ver scripts/calibrate_threshold.py):
# 0.76 acepta el 100 % de las preguntas válidas de desarrollo. Es una guarda gruesa:
# lo ajeno al curso lo filtra antes la lógica de decisión, y lo "sin evidencia",
# la instrucción de responder solo con los fragmentos.
RAG_MIN_SCORE = float(os.getenv("RAG_MIN_SCORE", "0.76") or 0.76)

# Modelo por API (decisión 5): clasifica (respaldo) y redacta
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5")
LLM_EFFORT = os.getenv("LLM_EFFORT", "low")          # low | medium | high
# Incluye los tokens de razonamiento del modelo: con 2048 una respuesta se cortó (stop_reason=max_tokens).
LLM_MAX_TOKENS = _int("LLM_MAX_TOKENS", 4096)
CLASSIFIER_MIN_CONFIDENCE = float(os.getenv("CLASSIFIER_MIN_CONFIDENCE", "0.6") or 0.6)

# Few-shot dinámico (Ruta 2): classification | similarity | off
FEWSHOT_MODE = os.getenv("FEWSHOT_MODE", "classification").strip().lower()
FEWSHOT_K = _int("FEWSHOT_K", 3)
BANK_DIR = DATA_DIR / "bank"

# Trazas
TRACES_DIR = Path(os.getenv("TRACES_DIR", "").strip() or ROOT / "traces")
