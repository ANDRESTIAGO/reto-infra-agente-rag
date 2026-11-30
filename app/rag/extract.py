"""Extracción de texto citable: PDF por página y HTML por sección."""
import re
from pathlib import Path

import pymupdf
from bs4 import BeautifulSoup

from app.rag.chunking import Unit

MIN_WORDS = 15  # unidades más cortas (portadas, páginas en blanco) se descartan

# Líneas de índice tipo "1.2 Introducción ........ 14" contaminan la búsqueda.
DOT_LEADER = re.compile(r"(\.\s?){5,}\s*[\w.\-]{0,10}\s*$")   # "...... 14", "...... A.1-1"
TOC_PAGE_RATIO = 0.2   # si ≥20 % de las líneas son de índice, la página entera es índice
# A veces los puntos y el número de página quedan solos en otra línea: "......... 14"
DOTS_ONLY = re.compile(r"[.\s\d]*(\.\s?){5,}[.\s\divxlc]*", re.IGNORECASE)


def _clean_lines(text: str) -> str:
    lines = []
    for line in text.splitlines():
        line = " ".join(line.split())
        if line and not DOT_LEADER.search(line) and not DOTS_ONLY.fullmatch(line):
            lines.append(line)
    return "\n".join(lines)


# ── PDF ──────────────────────────────────────────────────────────────────────
def extract_pdf(path: Path, meta: dict) -> list[Unit]:
    units = []
    with pymupdf.open(path) as doc:
        for number, page in enumerate(doc, start=1):
            raw = page.get_text()
            raw_lines = [l for l in raw.splitlines() if l.strip()]
            toc_lines = sum(1 for l in raw_lines if DOT_LEADER.search(l.strip()))
            if raw_lines and toc_lines / len(raw_lines) >= TOC_PAGE_RATIO:
                continue                      # página de índice: no aporta contenido
            text = _clean_lines(raw)
            if len(text.split()) < MIN_WORDS:
                continue
            label = page.get_label()          # número impreso, si el PDF lo define
            locator = f"p. {number}"
            if label and label != str(number):
                locator += f" (impresa {label})"
            units.append(Unit(meta["id"], meta["title"], meta["url"], locator, number, None, text))
    return units


# ── HTML ─────────────────────────────────────────────────────────────────────
REMOVE_TAGS = ["script", "style", "noscript", "nav", "header", "footer", "aside",
               "form", "svg", "button", "iframe"]
REMOVE_SELECTORS = ["sup.reference", ".mw-editsection", ".navbox", ".reflist",
                    "#toc", ".toc", ".sidebar", ".breadcrumb", ".breadcrumbs",
                    "#overlay-element", ".dropdown-content"]   # menú lateral del SRE Book
HEADING_LEVEL = {"h1": 1, "h2": 2, "h3": 3}
BLOCKS = ["p", "li", "pre", "blockquote", "td", "th", "dt", "dd", "figcaption",
          "h4", "h5", "h6"]


def _pick_container(soup: BeautifulSoup):
    """Elige el contenedor con más texto en párrafos (el contenido principal)."""
    candidates = soup.select("main, article, [role=main], #content, #mw-content-text, "
                             ".content, #main-col-body")
    candidates = candidates or [soup.body or soup]
    return max(candidates, key=lambda c: sum(len(p.get_text()) for p in c.find_all("p")))


def _text(element) -> str:
    return " ".join(element.get_text(" ").split())


def extract_html(path: Path, meta: dict) -> list[Unit]:
    soup = BeautifulSoup(path.read_bytes(), "lxml")
    for tag in soup(REMOVE_TAGS):
        tag.decompose()
    for selector in REMOVE_SELECTORS:
        for tag in soup.select(selector):
            tag.decompose()

    container = _pick_container(soup)
    # Algunos RFC antiguos vienen como texto preformateado: un <pre> por página.
    pres = container.find_all("pre")
    if not container.find(list(HEADING_LEVEL)) and len(pres) > 5:
        return _extract_preformatted(pres, meta)

    units: list[Unit] = []
    stack: list[tuple[int, str]] = []   # títulos abiertos: [(nivel, texto), ...]
    buffer: list[str] = []

    def flush() -> None:
        text = "\n".join(buffer).strip()
        if len(text.split()) >= MIN_WORDS:
            # La cita usa los dos títulos más específicos: "Sección > Subsección"
            label = " > ".join(title for _, title in stack[-2:]) or "Introducción"
            units.append(Unit(meta["id"], meta["title"], meta["url"], f"§ {label}", None, label, text))
        buffer.clear()

    for element in container.find_all(list(HEADING_LEVEL) + BLOCKS):
        if element.name in HEADING_LEVEL:
            flush()                               # cambia la sección: cerrar la anterior
            level = HEADING_LEVEL[element.name]
            stack = [(lv, t) for lv, t in stack if lv < level] + [(level, _text(element))]
            continue
        if element.find_parent(BLOCKS):           # evita duplicar (p dentro de li, etc.)
            continue
        text = _text(element)
        if text:
            buffer.append(text)
    flush()
    return units


RFC_PAGE = re.compile(r"\[Page (\d+)\]")
# Títulos de sección del RFC: "4.1.2.  Client Hello" o "Appendix A.  State Machine"
RFC_SECTION = re.compile(r"^((?:\d+\.)+\d*|Appendix [A-Z](?:\.\d+)*\.)\s+[A-Z]")


def _extract_preformatted(pres, meta: dict) -> list[Unit]:
    """RFC en texto plano: cada <pre> es una página que termina en '[Page N]'.

    La cita combina página y sección: "p. 12, § 4.1.2. Client Hello".
    """
    units, section = [], None
    for pre in pres:
        raw = pre.get_text()
        match = RFC_PAGE.search(raw)
        page = int(match.group(1)) if match else None
        raw_lines = [l.strip() for l in raw.splitlines() if l.strip()]
        if raw_lines and sum(1 for l in raw_lines if DOT_LEADER.search(l)) / len(raw_lines) >= TOC_PAGE_RATIO:
            continue                          # página de índice del RFC
        lines = []
        for line in raw.splitlines():
            if RFC_PAGE.search(line) or line.startswith("RFC "):   # pie y encabezado de página
                continue
            stripped = line.strip()
            if RFC_SECTION.match(stripped) and not DOT_LEADER.search(stripped):
                section = " ".join(stripped.split())
            if stripped and not DOT_LEADER.search(stripped):
                lines.append(" ".join(stripped.split()))
        text = "\n".join(lines)
        if page is None or len(text.split()) < MIN_WORDS:
            continue
        locator = f"p. {page}" + (f", § {section}" if section else "")
        units.append(Unit(meta["id"], meta["title"], meta["url"], locator, page, section, text))
    return units


def extract(path: Path, meta: dict) -> list[Unit]:
    if path.suffix.lower() == ".pdf":
        return extract_pdf(path, meta)
    if path.suffix.lower() in (".html", ".htm"):
        return extract_html(path, meta)
    raise ValueError(f"Formato no soportado: {path.name}")
