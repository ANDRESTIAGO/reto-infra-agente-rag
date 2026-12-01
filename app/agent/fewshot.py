"""Selección de ejemplos del banco (few-shot dinámico).

Criterio por defecto (requisito de la Ruta 2): POR CLASIFICACIÓN — se toman ejemplos del mismo tipo
de pregunta que decidió la lógica de decisión. El banco se construye en la fase F7; mientras no
exista, se devuelve una lista vacía y la traza lo registra.
"""
import json

from app import config


def cargar_banco() -> dict[str, list[dict]]:
    banco: dict[str, list[dict]] = {}
    if not config.BANK_DIR.exists():
        return banco
    for archivo in sorted(config.BANK_DIR.glob("*.jsonl")):
        for linea in archivo.read_text(encoding="utf-8").splitlines():
            if linea.strip():
                ejemplo = json.loads(linea)
                banco.setdefault(ejemplo["tipo"], []).append(ejemplo)
    return banco


def seleccionar(tipo: str, pregunta: str, modo: str = config.FEWSHOT_MODE, k: int = config.FEWSHOT_K) -> list[dict]:
    if modo == "off":
        return []
    banco = cargar_banco()
    if modo == "classification":
        return banco.get(tipo, [])[:k]
    return []   # "similarity" se implementa en F8
