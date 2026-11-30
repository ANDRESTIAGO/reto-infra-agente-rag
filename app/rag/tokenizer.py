"""Conteo de tokens con el MISMO tokenizador del modelo de embeddings.

Contar con el tokenizador real garantiza que ningún fragmento supere el límite
de 512 tokens de e5-small (lo que pase de ahí el modelo lo cortaría sin avisar).
"""
from functools import lru_cache

from transformers import AutoTokenizer

from app.config import EMBEDDING_MODEL


@lru_cache(maxsize=1)
def _tokenizer():
    tok = AutoTokenizer.from_pretrained(EMBEDDING_MODEL)
    # Solo contamos tokens: el límite real lo garantiza la fragmentación.
    tok.model_max_length = 10**9
    return tok


def token_offsets(text: str) -> list[tuple[int, int]]:
    """Devuelve, para cada token, su posición (inicio, fin) en caracteres dentro de `text`."""
    encoded = _tokenizer()(text, add_special_tokens=False, return_offsets_mapping=True)
    return [tuple(span) for span in encoded["offset_mapping"]]
