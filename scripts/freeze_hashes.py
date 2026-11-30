"""Huellas SHA-256 de los archivos de evaluación tal como quedaron en el tag de congelamiento.

Calcula el hash sobre el contenido guardado en git (no sobre la copia local), así
cualquiera puede verificar que los archivos no cambiaron después de congelarlos.

Uso:
    python scripts/freeze_hashes.py                 # tag por defecto: eval-freeze-v1
    python scripts/freeze_hashes.py --check         # compara el tag con la copia actual
"""
import hashlib
import subprocess
import sys
from pathlib import Path

TAG = "eval-freeze-v1"
FILES = ["eval/questions.json", "eval/comparison_questions.json", "eval/README.md"]
ROOT = Path(__file__).resolve().parents[1]


def blob(ref: str, path: str) -> bytes:
    return subprocess.run(["git", "show", f"{ref}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout


def main() -> int:
    check = "--check" in sys.argv
    changed = 0
    for path in FILES:
        frozen = hashlib.sha256(blob(TAG, path)).hexdigest()
        line = f"{frozen}  {path}"
        if check:
            current = hashlib.sha256(blob("HEAD", path)).hexdigest()
            line += "  OK" if current == frozen else "  CAMBIÓ desde el congelamiento"
            changed += current != frozen
        print(line)
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
