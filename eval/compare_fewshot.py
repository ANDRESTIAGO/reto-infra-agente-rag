"""Comparación con banco de ejemplos y sin él (Ruta 2) sobre las 10 preguntas congeladas.

Protocolo completo: eval/results/comparacion/PROTOCOLO.md (escrito antes de medir).

    python -m eval.compare_fewshot congelar     # 1. decisión + fragmentos + calculadora, UNA vez (necesita Qdrant y API)
    python -m eval.compare_fewshot generar      # 2. redacta A (sin banco) y B (clasificación) con ese contexto (API)
    python -m eval.compare_fewshot calificar    # 3. C2, C3 y C5 por script + hoja a ciegas para C1 y C4
    python -m eval.compare_fewshot tabla        # 4. une la calificación manual con la automática

Por consola solo se imprimen ids, puntajes, tokens y latencias: nunca el texto de las preguntas.
"""
import csv
import json
import random
import re
import secrets
import statistics
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

from app import config
from app.agent import fewshot, prompts
from app.agent.decision import decidir, faltantes
from app.agent.generator import etiqueta_cita, generar
from app.tools import sla

ROOT = Path(__file__).resolve().parent
PREGUNTAS = ROOT / "comparison_questions.json"
SALIDA = ROOT / "results" / "comparacion"
CONTEXTO = SALIDA / "contexto.json"
RESPUESTAS = SALIDA / "respuestas.json"
AUTOMATICO = SALIDA / "automatico.json"
CLAVE = SALIDA / "clave_NO_ABRIR.json"
HOJA = SALIDA / "hoja_a_ciegas.md"
PLANILLA = SALIDA / "calificacion_manual.csv"
RESULTADOS = SALIDA / "RESULTADOS.md"

VERSIONES = {"A": "off", "B": "classification"}      # solo varía el bloque de ejemplos
NOMBRE_VERSION = {"A": "A — sin banco", "B": "B — banco por clasificación (tipo + tema)"}
CRITERIOS = ["C1", "C2", "C3", "C4", "C5"]
MAX_PALABRAS = 250


# ── utilidades ───────────────────────────────────────────────────────────────
def _leer(ruta: Path):
    return json.loads(ruta.read_text(encoding="utf-8"))


def _escribir(ruta: Path, datos) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class _HitCongelado:
    """Fragmento guardado en contexto.json con la misma forma que app.rag.retriever.Hit."""

    def __init__(self, d: dict):
        self.__dict__.update(d)


# ── 1. congelar ──────────────────────────────────────────────────────────────
def congelar() -> None:
    if CONTEXTO.exists():
        sys.exit(f"{CONTEXTO} ya existe: el contexto se congela una sola vez. Bórralo a mano si de verdad hay que repetir.")
    from app.llm.claude import ClaudeLLM
    from app.rag.retriever import has_evidence, retrieve

    llm = ClaudeLLM()
    salida = []
    for q in _leer(PREGUNTAS):
        d = decidir(q["pregunta"], llm, config.CLASSIFIER_MIN_CONFIDENCE)
        item = {"id": q["id"], "tipo_esperado": q["tipo"], "ruta_esperada": q["ruta_esperada"],
                "decision": {"tipo": d.tipo, "accion": d.accion, "via": d.via, "confianza": d.confianza},
                "fragmentos": [], "evidencia": None, "herramienta": None, "texto_fijo": None}
        if d.accion == "RAG":
            hits = retrieve(q["pregunta"])
            item["evidencia"] = has_evidence(hits, config.RAG_MIN_SCORE)
            item["fragmentos"] = [{**h.__dict__, "etiqueta": etiqueta_cita(h)} for h in hits]
            if not item["evidencia"]:
                item["texto_fijo"] = prompts.SIN_EVIDENCIA
        elif d.accion == "HERRAMIENTA":
            op, params = d.parametros.get("operacion", "ninguna"), d.parametros.get("parametros", {})
            falta = faltantes(op, params)
            item["herramienta"] = {"operacion": op, "entrada": params, "faltan": falta}
            if falta:
                item["texto_fijo"] = prompts.PEDIR_DATOS.format(faltan="; ".join(falta))
            else:
                res = sla.ejecutar(op, **params)
                item["herramienta"]["salida"] = res
                if not res["ok"]:
                    item["texto_fijo"] = prompts.ERROR_CALCULO.format(error=res["error"])
        salida.append(item)
        print(f"{q['id']}: esperado {q['ruta_esperada']:<20} decidido {d.accion:<11} tipo={d.tipo:<14} "
              f"vía={d.via:<13} evidencia={item['evidencia']} fijo={item['texto_fijo'] is not None}")
    _escribir(CONTEXTO, {"congelado": _ahora(), "modelo": config.ANTHROPIC_MODEL, "k": config.RAG_TOP_K,
                         "umbral": config.RAG_MIN_SCORE, "items": salida})
    print(f"\nContexto congelado en {CONTEXTO}")


# ── 2. generar ───────────────────────────────────────────────────────────────
def generar_respuestas() -> None:
    if RESPUESTAS.exists():
        sys.exit(f"{RESPUESTAS} ya existe: cada versión se genera una sola vez.")
    from app.llm.claude import ClaudeLLM

    llm = ClaudeLLM()
    preguntas = {q["id"]: q["pregunta"] for q in _leer(PREGUNTAS)}
    contexto = _leer(CONTEXTO)
    salida = []
    for item in contexto["items"]:
        fila = {"id": item["id"]}
        for version, modo in VERSIONES.items():
            if item["texto_fijo"] is not None:       # una guarda respondió: idéntico en ambas versiones
                fila[version] = {"texto": item["texto_fijo"], "guarda": True, "ejemplos": [],
                                 "tokens_entrada": 0, "tokens_salida": 0, "latencia_ms": 0}
                continue
            tipo = item["decision"]["tipo"]
            op = (item["herramienta"] or {}).get("operacion")
            ejemplos, detalle = fewshot.seleccionar_con_detalle(tipo, preguntas[item["id"]], modo, operacion=op)
            kwargs = {}
            if item["fragmentos"]:
                kwargs["hits"] = [_HitCongelado({k: v for k, v in f.items() if k != "etiqueta"})
                                  for f in item["fragmentos"]]
            if item["herramienta"] and item["herramienta"].get("salida"):
                kwargs["resultado_calculo"] = item["herramienta"]["salida"]
            gen = generar(llm, preguntas[item["id"]], tipo, ejemplos=ejemplos, **kwargs)
            fila[version] = {"texto": gen.text, "error": gen.error, "stop_reason": gen.stop_reason, "guarda": False,
                             "ejemplos": detalle.get("ejemplos", []), "temas_detectados": detalle.get("temas_detectados"),
                             "tokens_entrada": gen.input_tokens, "tokens_salida": gen.output_tokens,
                             "latencia_ms": gen.latency_ms}
            print(f"{item['id']} {version}: tokens {gen.input_tokens:>5}/{gen.output_tokens:<4} "
                  f"{gen.latency_ms:>6} ms  ejemplos={[e['id'] for e in detalle.get('ejemplos', [])]}"
                  + (f"  ERROR {gen.error}" if gen.error else ""))
        salida.append(fila)
    _escribir(RESPUESTAS, {"generado": _ahora(), "modelo": config.ANTHROPIC_MODEL, "effort": config.LLM_EFFORT,
                           "versiones": NOMBRE_VERSION, "items": salida})
    print(f"\nRespuestas en {RESPUESTAS}")


# ── 3. criterios automáticos ─────────────────────────────────────────────────
CITA = re.compile(r"\[[^\[\]]+?, [^\[\]]+\]")
VINETA = re.compile(r"^\s*(?:[•\-*–]|\d+[.)])\s+")
NO_EVIDENCIA = "no encontré evidencia"
ES = {"de", "la", "el", "que", "y", "en", "los", "las", "un", "una", "es", "se", "por", "con", "para", "del", "su", "al"}
EN = {"the", "of", "and", "to", "is", "in", "that", "for", "with", "are", "on", "as", "by", "it", "this"}


def aplica(item: dict) -> dict[str, bool]:
    """Criterios aplicables a una pregunta según la ruta decidida (PROTOCOLO.md §3)."""
    rag = item["decision"]["accion"] == "RAG"
    calc = bool(item["herramienta"] and (item["herramienta"].get("salida") or {}).get("ok"))
    return {"C1": True, "C2": rag and bool(item["evidencia"]), "C3": calc, "C4": rag, "C5": True}


def c2_citacion(texto: str, etiquetas: set[str]) -> tuple[bool, str]:
    citas = CITA.findall(texto)
    ajenas = [c for c in citas if c not in etiquetas]
    if ajenas:
        return False, f"{len(ajenas)} cita(s) que no son etiquetas de los fragmentos entregados"
    sin_cita = [ln for ln in texto.splitlines() if VINETA.match(ln) and not CITA.search(ln)]
    if sin_cita:
        return False, f"{len(sin_cita)} viñeta(s) o paso(s) sin cita"
    if not citas and NO_EVIDENCIA not in texto.lower():
        return False, "respuesta de contenido sin ninguna cita"
    return True, f"{len(citas)} cita(s) válidas"


def _decimal(txt: str) -> Decimal | None:
    try:
        return Decimal(txt.replace(" ", "").replace("%", "").replace(",", "."))
    except InvalidOperation:
        return None


def _sin_separador(texto: str) -> str:
    """Tolerancia declarada: coma o punto decimal (43,8 → 43.8) y espacio opcional antes de % (99,9% → 99.9 %)."""
    return re.sub(r"(\d)\s*%", r"\1 %", re.sub(r"(\d),(\d)", r"\1.\2", texto))


def _porcentajes(obj) -> set[Decimal]:
    texto = json.dumps(obj, ensure_ascii=False)
    return {v for v in (_decimal(p) for p in sla.extraer_porcentajes(texto)) if v is not None}


def c3_herramienta(texto: str, herramienta: dict) -> tuple[bool, str]:
    salida = herramienta["salida"]
    claves = ["disponibilidad_total", "disponibilidad", "caida_legible", "objetivo"]   # mismas que check_bank.py
    esperados = [str(salida["valores"][k]) for k in claves if k in salida["valores"]]
    normal = _sin_separador(texto)
    faltan = [v for v in esperados if _sin_separador(v) not in normal]
    if faltan:
        return False, f"no reproduce {len(faltan)} valor(es) de la calculadora"
    permitidos = _porcentajes(herramienta["entrada"]) | _porcentajes(salida["valores"])
    permitidos |= {Decimal(100) - p for p in permitidos}
    inventados = [p for p in (_decimal(x) for x in sla.extraer_porcentajes(texto))
                  if p is not None and not any(abs(p - q) < Decimal("0.00005") for q in permitidos)]
    if inventados:
        return False, f"{len(inventados)} porcentaje(s) que no están en la entrada ni en la salida"
    return True, f"{len(esperados)} valor(es) reproducidos"


def c5_idioma_extension(texto: str) -> tuple[bool, str]:
    palabras = texto.split()
    sin_citas = [w.lower().strip(".,;:¿?¡!()«»\"") for w in CITA.sub(" ", texto).split()]
    es, en = sum(w in ES for w in sin_citas), sum(w in EN for w in sin_citas)
    ok = len(palabras) <= MAX_PALABRAS and es > en
    return ok, f"{len(palabras)} palabras, marcadores es/en = {es}/{en}"


def calificar() -> None:
    contexto = {i["id"]: i for i in _leer(CONTEXTO)["items"]}
    respuestas = _leer(RESPUESTAS)["items"]
    automatico = []
    for fila in respuestas:
        item = contexto[fila["id"]]
        ap = aplica(item)
        etiquetas = {f["etiqueta"] for f in item["fragmentos"]}
        res = {"id": fila["id"], "aplica": ap}
        for version in VERSIONES:
            texto = fila[version]["texto"]
            notas = {}
            if ap["C2"]:
                notas["C2"] = c2_citacion(texto, etiquetas)
            if ap["C3"]:
                notas["C3"] = c3_herramienta(texto, item["herramienta"])
            notas["C5"] = c5_idioma_extension(texto)
            res[version] = {c: {"cumple": int(ok), "motivo": m} for c, (ok, m) in notas.items()}
        automatico.append(res)
        print(fila["id"], " ".join(f"{v}:" + ",".join(f"{c}={res[v][c]['cumple']}" for c in res[v]) for v in VERSIONES))
    _escribir(AUTOMATICO, {"calificado": _ahora(), "items": automatico})
    _hoja_a_ciegas(contexto, respuestas)


def _hoja_a_ciegas(contexto: dict, respuestas: list[dict]) -> None:
    """Hoja para C1 y C4: las dos respuestas de cada pregunta como X e Y, en orden aleatorio."""
    if CLAVE.exists():
        print(f"La hoja a ciegas ya existe ({CLAVE}); no se vuelve a sortear.")
        return
    semilla = secrets.randbits(32)
    rnd = random.Random(semilla)
    preguntas = {q["id"]: q["pregunta"] for q in _leer(PREGUNTAS)}
    clave, md, filas = {}, [], []
    md.append("# Hoja de calificación a ciegas (C1 y C4)\n")
    md.append("Para cada pregunta hay dos respuestas, **X** e **Y**, en orden aleatorio. No abras "
              "`clave_NO_ABRIR.json` ni `respuestas.json` hasta terminar. Escribe 1 (cumple) o 0 (no cumple) en "
              "`calificacion_manual.csv`; donde dice `-`, el criterio no aplica.\n")
    md.append("- **C1 Estructura:** sigue la plantilla de su tipo (definición: definición breve + viñetas; comparación: "
              "una línea por concepto + «• Aspecto: A … / B …» + frase final; procedimiento: pasos numerados + frase "
              "final; cálculo: resultado primero, luego fórmula, datos y convenciones; saludo: ≤ 3 frases; fuera de "
              "dominio: rechazo cortés + ejemplo de pregunta válida).")
    md.append("- **C4 Fidelidad:** no afirma nada que no esté en los fragmentos mostrados; si no hay evidencia, lo declara.\n")
    for fila in respuestas:
        item = contexto[fila["id"]]
        orden = ["A", "B"]
        rnd.shuffle(orden)
        clave[fila["id"]] = {"X": orden[0], "Y": orden[1]}
        ap = aplica(item)
        md.append(f"\n---\n\n## {fila['id']} · tipo decidido: {item['decision']['tipo']} · ruta: {item['decision']['accion']}\n")
        md.append(f"**Pregunta:** {preguntas[fila['id']]}\n")
        if item["fragmentos"]:
            md.append("<details><summary>Fragmentos entregados al modelo (para juzgar C4)</summary>\n")
            for f in item["fragmentos"]:
                md.append(f"**{f['etiqueta']}**\n\n> " + f["text"].replace("\n", " ") + "\n")
            md.append("</details>\n")
        if item["herramienta"]:
            md.append("**Calculadora:**\n\n```json\n" + json.dumps(item["herramienta"], ensure_ascii=False, indent=2) + "\n```\n")
        for letra in ("X", "Y"):
            md.append(f"### Respuesta {letra}\n\n" + fila[clave[fila["id"]][letra]]["texto"].strip() + "\n")
            filas.append({"id": fila["id"], "respuesta": letra, "C1": "", "C4": "" if ap["C4"] else "-"})
    HOJA.write_text("\n".join(md), encoding="utf-8")
    with PLANILLA.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "respuesta", "C1", "C4"])
        w.writeheader()
        w.writerows(filas)
    _escribir(CLAVE, {"semilla": semilla, "sorteado": _ahora(), "clave": clave})
    print(f"\nHoja a ciegas: {HOJA}\nPlanilla para llenar: {PLANILLA}")


# ── 4. tabla final ───────────────────────────────────────────────────────────
def tabla() -> None:
    contexto = {i["id"]: i for i in _leer(CONTEXTO)["items"]}
    auto = {i["id"]: i for i in _leer(AUTOMATICO)["items"]}
    resp = {i["id"]: i for i in _leer(RESPUESTAS)["items"]}
    clave = _leer(CLAVE)["clave"]
    manual: dict[tuple[str, str], dict] = {}
    with PLANILLA.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            version = clave[r["id"]][r["respuesta"]]
            for c in ("C1", "C4"):
                if r[c].strip() not in {"0", "1", "-"}:
                    sys.exit(f"{r['id']} {r['respuesta']} {c}: falta calificar (usa 1, 0 o -)")
            manual[(r["id"], version)] = r

    lineas = ["# Resultados — comparación con banco y sin banco\n",
              f"Modelo {_leer(RESPUESTAS)['modelo']} · contexto congelado {_leer(CONTEXTO)['congelado']} · "
              "criterio declarado en `eval/README.md` (tag `eval-freeze-v1`) y operacionalizado en `PROTOCOLO.md`.\n",
              "Celdas: 1 cumple · 0 no cumple · — no aplica.\n",
              "| Pregunta | Ruta | " + " | ".join(f"{c} A | {c} B" for c in CRITERIOS) + " |",
              "|---|---|" + "---|---|" * len(CRITERIOS)]
    totales = {v: [0, 0] for v in VERSIONES}
    for qid in sorted(auto):
        ap = auto[qid]["aplica"]
        celdas = []
        for c in CRITERIOS:
            for v in VERSIONES:
                if not ap[c]:
                    celdas.append("—")
                    continue
                valor = int(manual[(qid, v)][c]) if c in ("C1", "C4") else auto[qid][v][c]["cumple"]
                totales[v][0] += valor
                totales[v][1] += 1
                celdas.append(str(valor))
        lineas.append(f"| {qid} | {contexto[qid]['decision']['accion']} | " + " | ".join(celdas) + " |")

    lineas.append("\n## Resumen\n")
    lineas.append("| Versión | Criterios cumplidos | Puntaje | Tokens de entrada (prom.) | Tokens de salida (prom.) | Latencia del generador (prom.) |")
    lineas.append("|---|---|---|---|---|---|")
    for v in VERSIONES:
        gen = [resp[q][v] for q in resp if not resp[q][v]["guarda"]]
        ok, total = totales[v]
        lineas.append(f"| {NOMBRE_VERSION[v]} | {ok}/{total} | {ok / total:.0%} | "
                      f"{statistics.mean(g['tokens_entrada'] for g in gen):,.0f} | "
                      f"{statistics.mean(g['tokens_salida'] for g in gen):,.0f} | "
                      f"{statistics.mean(g['latencia_ms'] for g in gen) / 1000:.2f} s |")
    lineas.append("\nPromedios sobre las respuestas redactadas por el modelo (las guardas responden sin modelo).")
    medias = {v: [statistics.mean(resp[q][v][k] for q in resp if not resp[q][v]["guarda"])
                  for k in ("tokens_entrada", "latencia_ms")] for v in VERSIONES}
    lineas.append(f"\n**Costo del few-shot (B − A):** +{medias['B'][0] - medias['A'][0]:,.0f} tokens de entrada por "
                  f"respuesta ({medias['B'][0] / medias['A'][0] - 1:+.0%}) y {(medias['B'][1] - medias['A'][1]) / 1000:+.2f} s "
                  "de latencia media del generador.")
    lineas.append("\n## Motivos de los criterios automáticos no cumplidos\n")
    fallos = [f"- {qid} {v} {c}: {r['motivo']}" for qid in sorted(auto) for v in VERSIONES
              for c, r in auto[qid][v].items() if not r["cumple"]]
    lineas.extend(fallos or ["Ninguno: C2, C3 y C5 se cumplieron en todas las respuestas de ambas versiones."])
    lineas.append("\nLos motivos de los 0 manuales (C1, C4) están en `calificacion_manual_notas.md`.")
    RESULTADOS.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    for v in VERSIONES:
        print(f"{NOMBRE_VERSION[v]}: {totales[v][0]}/{totales[v][1]}")
    print(f"Tabla en {RESULTADOS}")


if __name__ == "__main__":
    pasos = {"congelar": congelar, "generar": generar_respuestas, "calificar": calificar, "tabla": tabla}
    if len(sys.argv) != 2 or sys.argv[1] not in pasos:
        sys.exit("uso: python -m eval.compare_fewshot {congelar|generar|calificar|tabla}")
    pasos[sys.argv[1]]()
