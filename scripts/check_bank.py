"""Verifica el banco de ejemplos (data/bank/*.jsonl) antes de usarlo en el few-shot.

Comprobaciones:
  1. FORMATO   - JSON válido, campos obligatorios, id único, tipo = nombre del archivo, mínimo por tipo.
  2. CITAS     - (definición, comparación, procedimiento) cada etiqueta [Fuente, ubicación] de la respuesta
                 corresponde a un fragmento REAL del corpus listado en "fuentes", y cada fuente se usa.
  3. CÁLCULO   - la respuesta reproduce exactamente los números que da la calculadora propia.
  4. ESTILO    - máximo 250 palabras; saludo y fuera de dominio sin citas.
  5. FUGA      - las preguntas del banco no copian ni parafrasean las preguntas congeladas de
                 eval/questions.json ni eval/comparison_questions.json:
                   a) coincidencia exacta normalizada,
                   b) trigramas de palabras (Jaccard),
                   c) similitud de embeddings (e5-small, coseno),
                   d) mismos números (el mismo cálculo con otra redacción, que los embeddings no detectan).
                 Por defecto solo imprime ids y puntajes (quien redacta el banco no ve el texto de la
                 evaluación). Con --mostrar imprime los pares más parecidos para la revisión manual.

Uso:
    python scripts/check_bank.py              # 1-5
    python scripts/check_bank.py --sin-fuga   # solo 1-4 (rápido, sin modelo de embeddings)
    python scripts/check_bank.py --mostrar    # revisión manual: textos de los pares más parecidos
"""
import argparse
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import config                                   # noqa: E402
from app.agent.decision import TIPOS, normalizar         # noqa: E402
from app.agent.generator import etiqueta_cita            # noqa: E402
from app.tools import sla                                # noqa: E402

TIPOS_RAG = {"definicion", "comparacion", "procedimiento"}
CAMPOS = {"id", "tipo", "tema", "pregunta", "respuesta"}
MIN_POR_TIPO = 15
MIN_TOTAL = 100
MAX_PALABRAS = 250
CITA = re.compile(r"\[[^\[\]]+?, (?:p\. \d+(?: \(impresa \d+\))?(?:, § [^\[\]]+)?|§ [^\[\]]+)\]")

# Umbrales de fuga (se marcan para revisión manual; no se aceptan sin revisar)
UMBRAL_TRIGRAMAS = 0.30
UMBRAL_COSENO = 0.92
TOP_REVISION = 10
EVAL_FILES = [config.ROOT / "eval" / "questions.json", config.ROOT / "eval" / "comparison_questions.json"]


def cargar_banco(bank_dir: Path = config.BANK_DIR) -> tuple[list[dict], list[str]]:
    ejemplos, errores = [], []
    for archivo in sorted(bank_dir.glob("*.jsonl")):
        for n, linea in enumerate(archivo.read_text(encoding="utf-8").splitlines(), start=1):
            if not linea.strip():
                continue
            try:
                e = json.loads(linea)
            except json.JSONDecodeError as exc:
                errores.append(f"{archivo.name}:{n} JSON inválido ({exc})")
                continue
            e["_archivo"] = archivo.stem
            ejemplos.append(e)
    return ejemplos, errores


def etiquetas_del_corpus(chunks_file: Path = config.CHUNKS_FILE) -> dict[str, str]:
    """chunk_id -> etiqueta de cita, construida igual que en el agente."""
    etiquetas = {}
    for linea in chunks_file.read_text(encoding="utf-8").splitlines():
        c = json.loads(linea)
        etiquetas[c["chunk_id"]] = etiqueta_cita(SimpleNamespace(citation=f"{c['title']} — {c['locator']}"))
    return etiquetas


def numeros_de_calculo(resultado: dict) -> list[str]:
    """Valores que la respuesta debe reproducir tal cual."""
    v = resultado["valores"]
    claves = ["disponibilidad_total", "disponibilidad", "caida_legible", "objetivo"]
    return [str(v[k]) for k in claves if k in v]


def verificar(ejemplos: list[dict], etiquetas: dict[str, str]) -> list[str]:
    errores = []
    vistos = set()
    por_tipo = {t: 0 for t in TIPOS}
    for e in ejemplos:
        ref = e.get("id", f"<sin id en {e['_archivo']}>")
        faltan = CAMPOS - e.keys()
        if faltan:
            errores.append(f"{ref}: faltan campos {sorted(faltan)}")
            continue
        if e["id"] in vistos:
            errores.append(f"{ref}: id repetido")
        vistos.add(e["id"])
        if e["tipo"] not in TIPOS:
            errores.append(f"{ref}: tipo desconocido '{e['tipo']}'")
            continue
        if e["tipo"] != e["_archivo"]:
            errores.append(f"{ref}: tipo '{e['tipo']}' en el archivo {e['_archivo']}.jsonl")
        por_tipo[e["tipo"]] += 1

        respuesta = e["respuesta"]
        palabras = len(re.findall(r"\w+", respuesta))
        if palabras > MAX_PALABRAS:
            errores.append(f"{ref}: {palabras} palabras (máximo {MAX_PALABRAS})")
        citas = set(CITA.findall(respuesta))

        if e["tipo"] in TIPOS_RAG:
            fuentes = e.get("fuentes") or []
            if not fuentes:
                errores.append(f"{ref}: sin 'fuentes'")
            desconocidas = [f for f in fuentes if f not in etiquetas]
            if desconocidas:
                errores.append(f"{ref}: fragmentos que no existen en el corpus {desconocidas}")
            validas = {etiquetas[f] for f in fuentes if f in etiquetas}
            for cita in sorted(citas - validas):
                errores.append(f"{ref}: la cita {cita} no corresponde a ninguna de sus fuentes")
            for etiqueta in sorted(validas - citas):
                errores.append(f"{ref}: la fuente {etiqueta} no se cita en la respuesta")
            if not citas:
                errores.append(f"{ref}: respuesta sin citas")
            # cualquier corchete que no tenga forma de cita válida
            for suelto in re.findall(r"\[[^\[\]]*\]", respuesta):
                if not CITA.fullmatch(suelto):
                    errores.append(f"{ref}: corchete con formato de cita inválido {suelto}")
        else:
            if citas:
                errores.append(f"{ref}: el tipo {e['tipo']} no debe citar fuentes")

        if e["tipo"] == "calculo":
            calc = e.get("calculo")
            if not calc:
                errores.append(f"{ref}: falta el campo 'calculo' (operacion y parametros)")
                continue
            resultado = sla.ejecutar(calc["operacion"], **calc.get("parametros", {}))
            if not resultado["ok"]:
                errores.append(f"{ref}: la calculadora rechaza los datos: {resultado['error']}")
                continue
            for valor in numeros_de_calculo(resultado):
                if valor not in respuesta:
                    errores.append(f"{ref}: la respuesta no reproduce el valor «{valor}» de la calculadora")
            if resultado["formula"] not in respuesta:
                errores.append(f"{ref}: la respuesta no incluye la fórmula «{resultado['formula']}»")
            for nota in resultado["notas"]:
                if nota not in respuesta:
                    errores.append(f"{ref}: la respuesta omite la nota «{nota}»")
            if not resultado["notas"] and "nota" in normalizar(respuesta):
                errores.append(f"{ref}: menciona notas aunque la calculadora no devolvió ninguna")

    for tipo, n in por_tipo.items():
        if n < MIN_POR_TIPO:
            errores.append(f"tipo {tipo}: {n} ejemplos (mínimo {MIN_POR_TIPO})")
    if len(ejemplos) < MIN_TOTAL:
        errores.append(f"banco: {len(ejemplos)} ejemplos (mínimo {MIN_TOTAL})")
    return errores


# ── Fuga contra la evaluación congelada ──────────────────────────────────────
def trigramas(texto: str) -> set[tuple[str, ...]]:
    palabras = re.findall(r"\w+", normalizar(texto))
    return {tuple(palabras[i:i + 3]) for i in range(len(palabras) - 2)}


def numeros(texto: str) -> frozenset[str]:
    """Números de la pregunta normalizados: '99,95 %', '99.95%' y '99.950' -> '99.95'."""
    salida = set()
    for n in re.findall(r"\d+(?:[.,]\d+)?", texto):
        n = n.replace(",", ".")
        salida.add(n.rstrip("0").rstrip(".") if "." in n else n)
    return frozenset(salida)


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def cargar_evaluacion() -> list[dict]:
    preguntas = []
    for archivo in EVAL_FILES:
        for q in json.loads(archivo.read_text(encoding="utf-8")):
            preguntas.append({"id": q["id"], "pregunta": q["pregunta"]})
    return preguntas


def revisar_fuga(ejemplos: list[dict], mostrar: bool) -> list[str]:
    from app.rag import embeddings                       # carga el modelo solo si hace falta

    evaluacion = cargar_evaluacion()
    vb = embeddings.embed_queries([e["pregunta"] for e in ejemplos])
    ve = embeddings.embed_queries([q["pregunta"] for q in evaluacion])

    def coseno(a, b) -> float:
        return float(sum(x * y for x, y in zip(a, b)))   # vectores ya normalizados

    pares = []
    for e, vbi in zip(ejemplos, vb):
        tb = trigramas(e["pregunta"])
        for q, vei in zip(evaluacion, ve):
            pares.append({
                "banco": e["id"], "eval": q["id"],
                "exacta": normalizar(e["pregunta"]) == normalizar(q["pregunta"]),
                "trigramas": round(jaccard(tb, trigramas(q["pregunta"])), 3),
                "coseno": round(coseno(vbi, vei), 4),
                "mismos_numeros": bool(numeros(e["pregunta"])) and numeros(e["pregunta"]) == numeros(q["pregunta"]),
                "_pb": e["pregunta"], "_pe": q["pregunta"]})

    errores = []
    for p in pares:
        motivos = []
        if p["exacta"]:
            motivos.append("coincidencia exacta")
        if p["trigramas"] >= UMBRAL_TRIGRAMAS:
            motivos.append(f"trigramas {p['trigramas']}")
        if p["coseno"] >= UMBRAL_COSENO:
            motivos.append(f"coseno {p['coseno']}")
        if p["mismos_numeros"]:
            motivos.append("mismos números")
        if motivos:
            errores.append(f"FUGA? {p['banco']} ~ {p['eval']}: {', '.join(motivos)}")

    maximo_tri = max(p["trigramas"] for p in pares)
    print(f"\nFuga: {len(ejemplos)} preguntas del banco × {len(evaluacion)} congeladas = {len(pares)} pares")
    print(f"  coincidencias exactas: {sum(p['exacta'] for p in pares)}")
    print(f"  pares con los mismos números: {sum(p['mismos_numeros'] for p in pares)}")
    print(f"  trigramas máx.: {maximo_tri}  (umbral {UMBRAL_TRIGRAMAS})")
    print(f"  coseno máx.:    {max(p['coseno'] for p in pares)}  (umbral {UMBRAL_COSENO})")
    print(f"\n  {TOP_REVISION} pares más parecidos por embeddings (para revisión manual):")
    for p in sorted(pares, key=lambda p: -p["coseno"])[:TOP_REVISION]:
        print(f"    {p['banco']:<10} ~ {p['eval']:<8} coseno={p['coseno']}  trigramas={p['trigramas']}")
        if mostrar:
            print(f"        banco: {p['_pb']}\n        eval:  {p['_pe']}")
    return errores


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sin-fuga", action="store_true", help="omite la revisión de fuga (sin embeddings)")
    ap.add_argument("--mostrar", action="store_true", help="imprime los textos de los pares más parecidos")
    args = ap.parse_args()

    ejemplos, errores = cargar_banco()
    errores += verificar(ejemplos, etiquetas_del_corpus())
    conteo = {t: sum(e.get("tipo") == t for e in ejemplos) for t in TIPOS}
    print(f"Banco: {len(ejemplos)} ejemplos  " + "  ".join(f"{t}={n}" for t, n in conteo.items()))
    if not args.sin_fuga and ejemplos:
        errores += revisar_fuga(ejemplos, args.mostrar)

    if errores:
        print(f"\n{len(errores)} problema(s):")
        for err in errores:
            print("  -", err)
        return 1
    print("\nOK: formato, citas, cálculos, estilo" + ("" if args.sin_fuga else " y fuga"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
