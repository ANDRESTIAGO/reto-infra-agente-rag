"""Genera las trazas de demostración versionadas en docs/trazas/ (decisión del agente en cada conversación).

Ejecuta el ciclo real del agente (decisión, RAG/herramienta, few-shot, Claude Haiku) para una lista de preguntas y
guarda cada traza completa en docs/trazas/<nombre>.jsonl, más un resumen legible en docs/trazas/<nombre>.md.
No usa Telegram: llama a app.agent.core.responder igual que el bot.

    python scripts/trazas_demo.py docs/trazas/preguntas_demo.json  docs/trazas/01_recorrido
    python scripts/trazas_demo.py docs/trazas/preguntas_error.json docs/trazas/02_error_antes

Necesita Qdrant encendido (docker compose up -d qdrant) y ANTHROPIC_API_KEY en .env.
"""
import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.agent.core import responder  # noqa: E402


def resumen(t: dict) -> str:
    d = t["decision"]
    partes = [f"vía **{d['via']}** → tipo `{d['tipo']}` → acción **{d['accion']}** (confianza {d['confianza']})"]
    if t.get("recuperacion"):
        r = t["recuperacion"]
        top = r["fragmentos"][0] if r["fragmentos"] else {}
        partes.append(f"RAG k={r['k']}, mejor puntaje {top.get('puntaje')} ({top.get('cita')}), "
                      f"evidencia={r['evidencia']} (umbral {r['umbral']})")
    if t.get("herramienta"):
        h = t["herramienta"]
        salida = h.get("salida") or {}
        estado = ("ok" if salida.get("ok") else f"error: {salida.get('error')}") if salida else f"faltan: {h['faltan']}"
        partes.append(f"herramienta `{h['operacion']}` con {json.dumps(h['entrada'], ensure_ascii=False)} → {estado}")
    if t.get("fewshot"):
        f = t["fewshot"]
        partes.append(f"few-shot {f.get('criterio')}: temas {f.get('temas_detectados')}, "
                      f"ejemplos {[e['id'] for e in f.get('ejemplos', [])]}")
    if t.get("generador"):
        g = t["generador"]
        partes.append(f"generador {g['modelo']}: {g['tokens_entrada']}/{g['tokens_salida']} tokens, {g['latencia_ms']} ms")
    else:
        partes.append("respuesta fija (guarda), sin llamar al generador")
    return "\n".join(f"- {p}" for p in partes)


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit("uso: python scripts/trazas_demo.py <preguntas.json> <salida sin extensión>")
    preguntas = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    salida = Path(sys.argv[2])
    salida.parent.mkdir(parents=True, exist_ok=True)
    trazas = []
    for i, item in enumerate(preguntas, start=1):
        r = responder(item["pregunta"], guardar_traza=False)
        t = asdict(r.traza)
        t["demo"] = {"n": i, "proposito": item["proposito"]}
        trazas.append(t)
        d = t["decision"]
        print(f"{i:>2}. {d['via']:<26} {d['tipo']:<14} {d['accion']:<11} {t['latencia_total_ms']:>6} ms  {item['proposito']}")
    with salida.with_suffix(".jsonl").open("w", encoding="utf-8", newline="\n") as fh:
        for t in trazas:
            fh.write(json.dumps(t, ensure_ascii=False) + "\n")
    md = [f"# Trazas: {salida.name}\n",
          f"Generadas con `python scripts/trazas_demo.py {sys.argv[1]} {sys.argv[2]}`. "
          f"Traza completa (JSON por línea) en `{salida.with_suffix('.jsonl').name}`.\n"]
    for t in trazas:
        md.append(f"## {t['demo']['n']}. {t['pregunta']}\n")
        md.append(f"*Propósito:* {t['demo']['proposito']} · `trace_id` {t['trace_id']} · {t['fecha']} · "
                  f"latencia total {t['latencia_total_ms']} ms\n")
        md.append(resumen(t) + "\n")
        md.append("**Respuesta:**\n\n" + "\n".join("> " + ln for ln in t["respuesta"].splitlines()) + "\n")
    salida.with_suffix(".md").write_text("\n".join(md), encoding="utf-8")
    print(f"\n{len(trazas)} trazas en {salida.with_suffix('.jsonl')} y {salida.with_suffix('.md')}")


if __name__ == "__main__":
    main()
