"""Calibra el umbral de relevancia del RAG (RAG_MIN_SCORE).

Compara el puntaje del MEJOR fragmento para preguntas del dominio y fuera de él.
El umbral propuesto es el punto medio entre el peor caso del dominio y el mejor
caso fuera de dominio. Usa preguntas de desarrollo (eval/dev/), nunca las de evaluación.

Uso (desde la raíz del repositorio, con Qdrant levantado e indexado):
    python scripts/calibrate_threshold.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.rag.retriever import retrieve  # noqa: E402

QUERIES = Path(__file__).resolve().parents[1] / "eval" / "dev" / "calibration_queries.json"


def top_scores(questions: list[str]) -> list[tuple[float, str, str]]:
    rows = []
    for q in questions:
        best = retrieve(q, k=1)[0]
        rows.append((best.score, q, best.citation))
    return sorted(rows)


def main() -> None:
    data = json.loads(QUERIES.read_text(encoding="utf-8"))
    groups = {
        "en_dominio": top_scores(data["en_dominio"]),
        "dominio_sin_evidencia": top_scores(data["dominio_sin_evidencia"]),
        "fuera_de_dominio": top_scores(data["fuera_de_dominio"]),
    }
    for name, rows in groups.items():
        print(f"\n{name.upper()} (puntaje del mejor fragmento, de menor a mayor)")
        for score, q, cite in rows:
            print(f"  {score:.3f}  {q}\n          -> {cite}")

    # Efecto de cada umbral candidato: qué porcentaje de cada grupo queda por encima.
    print("\numbral | acepta en dominio | bloquea sin evidencia | bloquea fuera de dominio")
    for t in [x / 100 for x in range(74, 85)]:
        ok_in = sum(s >= t for s, _, _ in groups["en_dominio"]) / len(groups["en_dominio"])
        blk_gap = sum(s < t for s, _, _ in groups["dominio_sin_evidencia"]) / len(groups["dominio_sin_evidencia"])
        blk_out = sum(s < t for s, _, _ in groups["fuera_de_dominio"]) / len(groups["fuera_de_dominio"])
        print(f" {t:.2f}  |      {ok_in:6.0%}       |        {blk_gap:6.0%}         |        {blk_out:6.0%}")


if __name__ == "__main__":
    main()
