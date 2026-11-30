"""Descarga el corpus del RAG a partir de data/sources.json y genera data/SOURCES.md.

Uso:
    python scripts/download_corpus.py            # descarga lo que falte y regenera SOURCES.md
    python scripts/download_corpus.py --verify   # solo comprueba las huellas SHA-256 guardadas

- Las fuentes con "redistributable": true se guardan en data/corpus/ (se versionan en Git).
- Las fuentes con "redistributable": false se guardan en data/corpus/restricted/ (ignorado por Git).
- Si una fuente tiene "license_check", el texto descargado debe contener ese patrón;
  si no lo contiene, la fuente se descarta (no se guarda).
Solo usa la biblioteca estándar de Python.
"""
import datetime as dt
import hashlib
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data" / "sources.json"
LOCK = ROOT / "data" / "sources.lock.json"
SOURCES_MD = ROOT / "data" / "SOURCES.md"
CORPUS = ROOT / "data" / "corpus"
RESTRICTED = CORPUS / "restricted"
USER_AGENT = "reto-infra-corpus-downloader/1.0 (academic project)"


def target_path(src: dict) -> Path:
    folder = CORPUS if src["redistributable"] else RESTRICTED
    return folder / src["file"]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def download(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def load_lock() -> dict:
    return json.loads(LOCK.read_text(encoding="utf-8")) if LOCK.exists() else {}


def verify() -> int:
    lock, bad = load_lock(), 0
    for sid, info in lock.items():
        path = ROOT / info["path"]
        if not path.exists():
            print(f"FALTA     {sid}: {info['path']}")
            bad += 1
        elif sha256(path.read_bytes()) != info["sha256"]:
            print(f"DISTINTO  {sid}: la huella no coincide")
            bad += 1
        else:
            print(f"OK        {sid}")
    return 1 if bad else 0


def main() -> int:
    sources = json.loads(MANIFEST.read_text(encoding="utf-8"))
    lock = load_lock()
    CORPUS.mkdir(parents=True, exist_ok=True)
    RESTRICTED.mkdir(parents=True, exist_ok=True)

    for src in sources:
        path = target_path(src)
        if path.exists() and src["id"] in lock:
            print(f"YA ESTÁ   {src['id']}")
            continue
        try:
            data = download(src["url"])
        except Exception as exc:  # red caída, 404, etc.
            print(f"ERROR     {src['id']}: {exc}")
            continue
        pattern = src.get("license_check")
        if pattern and not re.search(pattern, data.decode("utf-8", "ignore")):
            print(f"DESCARTADA {src['id']}: no se encontró la licencia esperada")
            lock.pop(src["id"], None)
            continue
        path.write_bytes(data)
        lock[src["id"]] = {
            "path": path.relative_to(ROOT).as_posix(),
            "sha256": sha256(data),
            "bytes": len(data),
            "downloaded": dt.date.today().isoformat(),
        }
        print(f"DESCARGADA {src['id']} ({len(data) / 1024:.0f} KB)")

    LOCK.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    write_sources_md(sources, lock)
    return 0


def write_sources_md(sources: list, lock: dict) -> None:
    lines = [
        "# Fuentes del corpus",
        "",
        "Generado por `scripts/download_corpus.py` a partir de `data/sources.json`.",
        "Las huellas SHA-256 permiten verificar que los archivos no cambiaron (`--verify`).",
        "",
        "| # | Documento | Tema | Licencia | Archivo | Tamaño | SHA-256 (inicio) | Descargado |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, src in enumerate(sources, start=1):
        info = lock.get(src["id"])
        if info:
            archivo = f"`{info['path']}`" + ("" if src["redistributable"] else " (no versionado)")
            tam = f"{info['bytes'] / 1024:.0f} KB"
            huella, fecha = f"`{info['sha256'][:16]}`", info["downloaded"]
        else:
            archivo, tam, huella, fecha = "— (no descargado / descartado)", "—", "—", "—"
        lines.append(
            f"| {i} | [{src['title']}]({src['url']}) | {src['topic']} | {src['license']} "
            f"| {archivo} | {tam} | {huella} | {fecha} |"
        )
    SOURCES_MD.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.exit(verify() if "--verify" in sys.argv else main())
