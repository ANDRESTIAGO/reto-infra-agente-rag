"""Una traza por consulta, en formato JSONL (una línea JSON por consulta).

Registra el camino completo: regla o clasificador que decidió, acción, fragmentos con puntaje,
entrada/salida de la herramienta, ejemplos usados, modelo, tokens y latencias.
El identificador del chat se guarda como hash para no exponer datos personales.
"""
import hashlib
import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

from app import config


def hash_chat(chat_id) -> str | None:
    if chat_id is None:
        return None
    return "sha256:" + hashlib.sha256(str(chat_id).encode()).hexdigest()[:12]


@dataclass
class Traza:
    pregunta: str
    chat: str | None = None
    trace_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    fecha: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    decision: dict = field(default_factory=dict)
    recuperacion: dict | None = None
    herramienta: dict | None = None
    fewshot: dict | None = None
    generador: dict | None = None
    respuesta: str = ""
    latencia_total_ms: int = 0

    def guardar(self) -> None:
        config.TRACES_DIR.mkdir(parents=True, exist_ok=True)
        archivo = config.TRACES_DIR / f"trazas-{self.fecha[:10]}.jsonl"
        with archivo.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(asdict(self), ensure_ascii=False) + "\n")
