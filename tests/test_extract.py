"""Pruebas de la extracción HTML: secciones citables y limpieza de ruido."""
from app.rag.extract import extract_html

META = {"id": "demo", "title": "Demo", "url": "https://ejemplo.org"}
LOREM = "palabra " * 20  # supera el mínimo de palabras por unidad

HTML = f"""
<html><body>
  <nav><p>Menú que no debe aparecer {LOREM}</p></nav>
  <main>
    <h1>Título de la página</h1>
    <p>Introducción {LOREM}</p>
    <h2>Disponibilidad</h2>
    <p>Texto de disponibilidad {LOREM}</p>
    <h3>Nueves</h3>
    <ul><li><p>Elemento con párrafo dentro {LOREM}</p></li></ul>
    <h2>Balanceo</h2>
    <p>Texto de balanceo {LOREM}</p>
  </main>
  <footer><p>Pie de página {LOREM}</p></footer>
</body></html>
"""


def _units(tmp_path):
    path = tmp_path / "demo.html"
    path.write_text(HTML, encoding="utf-8")
    return extract_html(path, META)


def test_secciones_en_orden(tmp_path):
    # La cita usa los dos títulos más específicos que estén abiertos.
    labels = [u.section for u in _units(tmp_path)]
    assert labels == ["Título de la página",
                      "Título de la página > Disponibilidad",
                      "Disponibilidad > Nueves",
                      "Título de la página > Balanceo"]


def test_quita_menu_y_pie(tmp_path):
    text = " ".join(u.text for u in _units(tmp_path))
    assert "Menú" not in text and "Pie de página" not in text


def test_no_duplica_parrafo_dentro_de_lista(tmp_path):
    nueves = [u for u in _units(tmp_path) if u.section == "Disponibilidad > Nueves"][0]
    assert nueves.text.count("Elemento con párrafo dentro") == 1
