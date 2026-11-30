"""Pruebas de la fragmentación con un tokenizador simple (una palabra = un token)."""
import re

import pytest

from app.rag.chunking import Unit, chunk_unit, split_into_windows


def word_offsets(text: str) -> list[tuple[int, int]]:
    return [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]


def make_unit(n_words: int, page: int | None = 7) -> Unit:
    text = " ".join(f"w{i}" for i in range(n_words))
    return Unit("doc", "Documento", "https://ejemplo.org", f"p. {page}", page, None, text)


def test_ventanas_con_solapamiento():
    assert split_into_windows(1000, 400, 60) == [(0, 400), (340, 740), (680, 1000)]


def test_texto_corto_da_una_sola_ventana():
    assert split_into_windows(120, 400, 60) == [(0, 120)]


def test_texto_vacio_no_da_ventanas():
    assert split_into_windows(0, 400, 60) == []


@pytest.mark.parametrize("size,overlap", [(0, 0), (100, 100), (100, -1)])
def test_parametros_invalidos(size, overlap):
    with pytest.raises(ValueError):
        split_into_windows(10, size, overlap)


def test_ningun_fragmento_supera_el_tamano():
    chunks = chunk_unit(make_unit(1000), word_offsets, size=400, overlap=60)
    assert len(chunks) == 3
    assert all(c.n_tokens <= 400 for c in chunks)


def test_solapamiento_real_entre_fragmentos():
    a, b = chunk_unit(make_unit(800), word_offsets, size=400, overlap=60)[:2]
    assert a.text.split()[-60:] == b.text.split()[:60]


def test_conserva_pagina_y_cita():
    chunks = chunk_unit(make_unit(500, page=12), word_offsets, size=400, overlap=60)
    assert {c.page for c in chunks} == {12}
    assert all(c.locator == "p. 12" for c in chunks)
    assert chunks[0].chunk_id == "doc|p. 12|0"
