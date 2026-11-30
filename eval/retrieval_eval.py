"""Mide la recuperación (hits@k) sobre el conjunto de evaluación congelado.

Criterio declarado en eval/README.md antes de medir:
  acierto = algún fragmento de los k primeros es del documento esperado y
  (PDF/RFC) su página está en `paginas`, o (HTML) su sección contiene algún texto de `secciones`.
  k oficial = 4; @1, @3 y @5 se informan como complemento.

Uso (desde la raíz del repositorio, con Qdrant indexado):
    python -m eval.retrieval_eval
Genera eval/results/retrieval_report.md
"""
import json
from pathlib import Path

from app.rag.retriever import retrieve

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = ROOT / "eval" / "questions.json"
REPORT = ROOT / "eval" / "results" / "retrieval_report.md"
K_OFFICIAL, K_MAX = 4, 5


def is_hit(hit, source: dict) -> bool:
    if hit.doc_id != source["doc_id"]:
        return False
    if "paginas" in source:
        return hit.page in source["paginas"]
    return any(s in (hit.section or "") for s in source["secciones"])


def first_hit_rank(question: dict) -> tuple[int | None, list]:
    hits = retrieve(question["pregunta"], k=K_MAX)
    for rank, hit in enumerate(hits, start=1):
        if is_hit(hit, question["fuente"]):
            return rank, hits
    return None, hits


def main() -> None:
    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    rows, ranks = [], []
    for q in questions:
        rank, hits = first_hit_rank(q)
        ranks.append(rank)
        expected = q["fuente"]["doc_id"] + " " + (
            "p. " + ", ".join(map(str, q["fuente"]["paginas"])) if "paginas" in q["fuente"]
            else "§ " + " / ".join(q["fuente"]["secciones"]))
        top1 = hits[0].citation if hits else "—"
        ok = rank is not None and rank <= K_OFFICIAL
        rows.append(f"| {q['id']} | {q['pregunta']} | {expected} | {rank or '—'} | {'✅' if ok else '❌'} | "
                    f"{top1} ({hits[0].score:.3f}) |")

    n = len(questions)

    def at(k: int) -> int:
        return sum(1 for r in ranks if r is not None and r <= k)

    lines = [
        "# Evaluación de la recuperación (hits@k)",
        "",
        f"Conjunto congelado: `eval/questions.json` (tag `eval-freeze-v1`). **k declarado = {K_OFFICIAL}.**",
        "Acierto: algún fragmento de los k primeros es del documento esperado y de la página/sección esperada.",
        "",
        f"## Resultado oficial: hits@{K_OFFICIAL} = **{at(K_OFFICIAL)}/{n}** ({at(K_OFFICIAL) / n:.0%})",
        "",
        f"Complemento: hits@1 = {at(1)}/{n} · hits@3 = {at(3)}/{n} · hits@5 = {at(5)}/{n}",
        "",
        "| Id | Pregunta | Fuente esperada | Posición del primer acierto | Acierto @4 | Primer resultado (puntaje) |",
        "|---|---|---|---|---|---|",
        *rows,
    ]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[:9]))
    for r in rows:
        if "❌" in r:
            print("FALLO:", r)


if __name__ == "__main__":
    main()
