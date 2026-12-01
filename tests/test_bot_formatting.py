"""Pruebas del formato para Telegram (sin conexión)."""
from app.bot.formatting import a_html_telegram, dividir


def test_negritas_y_titulos():
    assert a_html_telegram("**Disponibilidad total: 99,9 %**") == "<b>Disponibilidad total: 99,9 %</b>"
    assert a_html_telegram("## Resumen") == "<b>Resumen</b>"


def test_escapa_html_peligroso():
    assert a_html_telegram("a < b & c > d") == "a &lt; b &amp; c &gt; d"


def test_conserva_citas():
    assert "[NIST SP 800-145, p. 6]" in a_html_telegram("Texto [NIST SP 800-145, p. 6].")


def test_divide_mensajes_largos_por_lineas():
    texto = "\n".join(f"línea {i} " + "x" * 90 for i in range(100))   # ~10 000 caracteres
    partes = dividir(texto, 4096)
    assert len(partes) == 3
    assert all(len(p) <= 4096 for p in partes)
    assert "\n".join(partes) == texto


def test_linea_gigante_se_corta():
    partes = dividir("y" * 9000, 4096)
    assert [len(p) for p in partes] == [4096, 4096, 808]


def test_texto_corto_queda_igual():
    assert dividir("hola") == ["hola"]
