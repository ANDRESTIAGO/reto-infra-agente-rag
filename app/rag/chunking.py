"""Fragmentación por tokens con solapamiento, sin cruzar páginas ni secciones.

Una "unidad" es un bloque de texto con UNA sola ubicación citable (una página de
PDF o una sección de HTML). Cada unidad se parte por separado, así ningún
fragmento mezcla dos páginas y la cita siempre es exacta.
"""
from dataclasses import asdict, dataclass
from typing import Callable

# Función que devuelve las posiciones (inicio, fin) de cada token de un texto.
OffsetsFn = Callable[[str], list[tuple[int, int]]]


@dataclass
class Unit:
    doc_id: str
    title: str
    url: str
    locator: str          # texto de la cita: "p. 12" o "§ Indicators"
    page: int | None      # página del PDF (1 = primera), None en HTML
    section: str | None   # sección del HTML, None en PDF
    text: str


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    title: str
    url: str
    locator: str
    page: int | None
    section: str | None
    text: str
    n_tokens: int

    def to_dict(self) -> dict:
        return asdict(self)


def split_into_windows(n_tokens: int, size: int, overlap: int) -> list[tuple[int, int]]:
    """Rangos [inicio, fin) de tokens: ventanas de `size` que se solapan `overlap` tokens."""
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("Se requiere size > 0 y 0 <= overlap < size")
    windows, start = [], 0
    while start < n_tokens:
        end = min(start + size, n_tokens)
        windows.append((start, end))
        if end == n_tokens:
            break
        start = end - overlap          # retrocede `overlap` tokens para el solapamiento
    return windows


def _expand_to_words(text: str, start: int, end: int) -> tuple[int, int]:
    """Amplía el corte para no partir palabras a la mitad."""
    while start > 0 and not text[start - 1].isspace():
        start -= 1
    while end < len(text) and not text[end].isspace():
        end += 1
    return start, end


def chunk_unit(unit: Unit, offsets_fn: OffsetsFn, size: int, overlap: int) -> list[Chunk]:
    spans = offsets_fn(unit.text)
    chunks = []
    for k, (i, j) in enumerate(split_into_windows(len(spans), size, overlap)):
        start, end = _expand_to_words(unit.text, spans[i][0], spans[j - 1][1])
        text = unit.text[start:end].strip()
        if not text:
            continue
        chunks.append(Chunk(
            chunk_id=f"{unit.doc_id}|{unit.locator}|{k}",
            doc_id=unit.doc_id, title=unit.title, url=unit.url,
            locator=unit.locator, page=unit.page, section=unit.section,
            text=text, n_tokens=len(offsets_fn(text)),   # conteo real tras ajustar palabras
        ))
    return chunks


def chunk_units(units: list[Unit], offsets_fn: OffsetsFn, size: int, overlap: int) -> list[Chunk]:
    return [c for u in units for c in chunk_unit(u, offsets_fn, size, overlap)]
