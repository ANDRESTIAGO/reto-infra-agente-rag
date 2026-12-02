"""Lógica de decisión del agente — escrita desde cero (sin agentes prefabricados).

Orden de la decisión (decisión 10 de la bitácora):
  1. Reglas deterministas propias (R1, R2): si una aplica, decide el TIPO sin llamar al modelo.
     1b. R2 (cálculo) igual llama al clasificador para extraer parámetros; si este dice otro tipo con
         confianza y sin operación, R2 se descarta (corrección documentada en docs/trazas/).
  2. Si ninguna regla aplica: clasificador por API (Claude Haiku) con etiquetas cerradas y confianza.
  3. Si el clasificador falla o su confianza es baja: respaldo por palabras clave.
  4. Si aún no hay tipo: RAG por defecto (la ruta más segura: si no hay evidencia, lo dice).
  5. La TABLA DE POLÍTICA traduce el tipo en una acción.
"""
import re
import unicodedata
from dataclasses import dataclass, field

TIPOS = ["definicion", "comparacion", "procedimiento", "calculo", "saludo_meta", "fuera_dominio"]

# Paso 5 — tabla de política: tipo de pregunta -> acción del agente
POLITICA = {
    "definicion": "RAG",
    "comparacion": "RAG",
    "procedimiento": "RAG",
    "calculo": "HERRAMIENTA",
    "saludo_meta": "DIRECTA",
    "fuera_dominio": "RECHAZO",
}
TIPO_POR_DEFECTO = "definicion"   # paso 4: ante la duda, RAG


@dataclass
class Decision:
    tipo: str
    accion: str
    via: str                     # "regla R1", "regla R2", "clasificador", "palabras clave", "por defecto"
    confianza: float = 1.0
    parametros: dict = field(default_factory=dict)
    detalle: dict = field(default_factory=dict)


def normalizar(texto: str) -> str:
    """Minúsculas y sin tildes, para que las reglas no dependan de la ortografía."""
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn").strip()


# ── Paso 1: reglas deterministas ─────────────────────────────────────────────
R1_SALUDO = re.compile(r"^(hola|buen[oa]s?( dias| tardes| noches)?|hey|saludos|gracias|/start|/help|ayuda)\b")
R1_META = re.compile(r"que (puedes|sabes) hacer|quien eres|como funcionas|para que sirves")
R1_MAX_PALABRAS = 4   # "hola, ¿qué es un SLO?" NO es un saludo: tiene una pregunta real
R2_TIENE_PORCENTAJE = re.compile(r"\d+(?:[.,]\d+)?\s*%|\bnueves\b")
R2_VERBO_CALCULO = re.compile(
    r"\bcalcul|\bcuant[oa]s?\b|\bcuanto tiempo\b|\bdowntime\b|tiempo de caida|\ben serie\b|\ben paralelo\b"
    r"|\bmttf\b|\bmttr\b|\bmtbf\b|\bcumple\b")
R2_TIEMPOS_MEDIOS = re.compile(r"\b(mttf|mtbf)\b.*\bmttr\b|\bmttr\b.*\b(mttf|mtbf)\b")


def aplicar_reglas(texto: str) -> Decision | None:
    t = normalizar(texto)
    saludo_corto = R1_SALUDO.search(t) and len(re.findall(r"\w+", t)) <= R1_MAX_PALABRAS
    if saludo_corto or R1_META.search(t):                              # R1: saludo o pregunta sobre el bot
        return Decision("saludo_meta", POLITICA["saludo_meta"], "regla R1")
    if (R2_TIENE_PORCENTAJE.search(t) and R2_VERBO_CALCULO.search(t)) or R2_TIEMPOS_MEDIOS.search(t):
        return Decision("calculo", POLITICA["calculo"], "regla R2")      # R2: porcentaje + verbo de cálculo
    return None


# ── Paso 3: respaldo por palabras clave (si el clasificador no está disponible) ─
PALABRAS_CLAVE = {
    "comparacion": ["diferencia", "diferencian", "versus", " vs ", "comparar", "frente a", "distingue"],
    "procedimiento": ["como se", "como funciona", "pasos", "proceso", "procedimiento", "calcula"],
    "definicion": ["que es", "que son", "define", "significa", "para que sirve", "cuales son"],
}
TEMAS_DEL_CURSO = ["disponibilidad", "sla", "slo", "nube", "cloud", "red", "servidor", "balance", "latencia",
                   "falla", "fallo", "distribuid", "contenedor", "virtual", "zero trust", "cifrado", "tls",
                   "autentic", "observab", "monitoreo", "traza", "finops", "costo", "adr", "diagrama",
                   "recuperacion", "rto", "rpo", "backup", "respaldo", "escalab", "infraestructura"]


def respaldo_palabras_clave(texto: str) -> Decision | None:
    t = f" {normalizar(texto)} "
    puntajes = {tipo: sum(p in t for p in palabras) for tipo, palabras in PALABRAS_CLAVE.items()}
    mejor = max(puntajes, key=puntajes.get)
    if puntajes[mejor] == 0:
        return None
    if not any(tema in t for tema in TEMAS_DEL_CURSO):
        return None                                   # sin tema del curso: no adivinamos
    return Decision(mejor, POLITICA[mejor], "palabras clave", confianza=0.5, detalle={"puntajes": puntajes})


# ── Paso 2: clasificador por API ─────────────────────────────────────────────
CLASIFICADOR_SISTEMA = """Clasificas preguntas para un asistente de la asignatura Infraestructura de TI \
(sistemas distribuidos, disponibilidad y SLA, balanceo de carga, observabilidad, FinOps, nube, \
continuidad y recuperación, documentación de arquitectura, seguridad de infraestructura).

Tipos (elige exactamente uno):
- definicion: pide qué es, qué significa o en qué consiste un concepto del curso.
- comparacion: pide diferencias o semejanzas entre conceptos del curso.
- procedimiento: pide cómo se hace, cómo funciona o los pasos de algo del curso.
- calculo: pide calcular disponibilidad, tiempo de caída permitido, cumplimiento de un SLA, \
disponibilidad de componentes en serie o en paralelo, o disponibilidad a partir de MTTF/MTTR.
- saludo_meta: saludos, agradecimientos o preguntas sobre el propio asistente.
- fuera_dominio: cualquier tema ajeno a la infraestructura de TI.

Si el tipo es calculo, extrae los parámetros que el usuario dio (no inventes los que falten: déjalos en null).
Operaciones: downtime_permitido (disponibilidad, periodo), disponibilidad_lograda (caida, unidad_caida, \
periodo, objetivo), serie (disponibilidades), paralelo (disponibilidades), desde_mttf_mttr (mttf, \
unidad_mttf, mttr, unidad_mttr). Periodos: dia, semana, mes, trimestre, anio. Unidades: s, min, h, d.
Escribe los porcentajes como texto con el signo, por ejemplo "99,95 %".
"confianza" es tu seguridad entre 0 y 1."""

_NULL_STR = {"type": ["string", "null"]}
_NULL_NUM = {"type": ["number", "null"]}
CLASIFICADOR_ESQUEMA = {
    "type": "object",
    "properties": {
        "tipo": {"type": "string", "enum": TIPOS},
        "confianza": {"type": "number"},
        "operacion": {"type": "string", "enum": ["downtime_permitido", "disponibilidad_lograda", "serie",
                                                 "paralelo", "desde_mttf_mttr", "ninguna"]},
        "disponibilidad": _NULL_STR,
        "disponibilidades": {"type": "array", "items": {"type": "string"}},
        "periodo": _NULL_STR,
        "caida": _NULL_NUM, "unidad_caida": _NULL_STR, "objetivo": _NULL_STR,
        "mttf": _NULL_NUM, "unidad_mttf": _NULL_STR, "mttr": _NULL_NUM, "unidad_mttr": _NULL_STR,
    },
    "required": ["tipo", "confianza", "operacion", "disponibilidad", "disponibilidades", "periodo", "caida",
                 "unidad_caida", "objetivo", "mttf", "unidad_mttf", "mttr", "unidad_mttr"],
    "additionalProperties": False,
}


def clasificar_con_llm(texto: str, llm) -> tuple[dict | None, object]:
    """Devuelve (salida_validada | None, resultado_crudo_del_llm)."""
    resultado = llm.complete(CLASIFICADOR_SISTEMA, texto, schema=CLASIFICADOR_ESQUEMA, max_tokens=1024)
    data = resultado.data
    if resultado.error or not data or data.get("tipo") not in TIPOS:
        return None, resultado
    return data, resultado


def parametros_de_calculo(data: dict | None) -> dict:
    """Convierte la salida del clasificador en parámetros para sla.ejecutar() (sin nulos)."""
    if not data:
        return {}
    operacion = data.get("operacion") or "ninguna"
    campos = {
        "downtime_permitido": {"disponibilidad": "disponibilidad", "periodo": "periodo"},
        "disponibilidad_lograda": {"caida": "caida", "unidad": "unidad_caida", "periodo": "periodo",
                                   "objetivo": "objetivo"},
        "serie": {"disponibilidades": "disponibilidades"},
        "paralelo": {"disponibilidades": "disponibilidades"},
        "desde_mttf_mttr": {"mttf": "mttf", "unidad_mttf": "unidad_mttf", "mttr": "mttr",
                            "unidad_mttr": "unidad_mttr"},
    }.get(operacion, {})
    params = {destino: data.get(origen) for destino, origen in campos.items()}
    params = {k: v for k, v in params.items() if v not in (None, [], "")}
    return {"operacion": operacion, "parametros": params}


# Parámetros obligatorios por operación (si faltan, el agente los pide en vez de inventarlos)
OBLIGATORIOS = {
    "downtime_permitido": {"disponibilidad": "el porcentaje de disponibilidad del SLA (por ejemplo, 99,9 %)"},
    "disponibilidad_lograda": {"caida": "cuánto tiempo estuvo caído el servicio (por ejemplo, 30 min)"},
    "serie": {"disponibilidades": "la disponibilidad de cada componente (por ejemplo, 99,9 %, 99,95 %)"},
    "paralelo": {"disponibilidades": "la disponibilidad de cada componente redundante"},
    "desde_mttf_mttr": {"mttf": "el tiempo medio entre fallas (MTTF)", "mttr": "el tiempo medio de recuperación (MTTR)"},
}


def faltantes(operacion: str, parametros: dict) -> list[str]:
    if operacion not in OBLIGATORIOS:
        return ["qué quieres calcular: tiempo de caída permitido, disponibilidad lograda, "
                "componentes en serie o en paralelo, o disponibilidad a partir de MTTF/MTTR"]
    return [desc for campo, desc in OBLIGATORIOS[operacion].items() if campo not in parametros]


def corrige_r2(decision: Decision | None, data: dict | None, min_confianza: float) -> bool:
    """R2 propone «cálculo» y el clasificador (que se llama igual para extraer parámetros) puede vetarlo.

    Error encontrado en las trazas (docs/trazas/02_error_antes.md): «¿Qué pasa si no se cumple un SLO de 99,9 %?»
    tiene porcentaje y el verbo «cumple», así que R2 la mandaba a la calculadora, que respondía pidiendo qué
    calcular. Se veta solo si el clasificador dice OTRO tipo, con confianza suficiente y SIN operación: si hubiera
    detectado una operación, el cálculo sigue siendo la ruta correcta.
    """
    return (decision is not None and decision.via == "regla R2" and bool(data)
            and data["tipo"] != "calculo" and data.get("operacion", "ninguna") == "ninguna"
            and data["confianza"] >= min_confianza)


# ── Decisión completa ────────────────────────────────────────────────────────
def decidir(texto: str, llm, min_confianza: float) -> Decision:
    decision = aplicar_reglas(texto)                                       # paso 1
    necesita_llm = decision is None or decision.tipo == "calculo"          # el cálculo necesita parámetros
    data, crudo = (clasificar_con_llm(texto, llm) if necesita_llm else (None, None))
    detalle = {"clasificador": data, "clasificador_error": getattr(crudo, "error", None),
               "clasificador_tokens": [getattr(crudo, "input_tokens", 0), getattr(crudo, "output_tokens", 0)],
               "clasificador_ms": getattr(crudo, "latency_ms", 0)}

    if corrige_r2(decision, data, min_confianza):                         # paso 1b (corrección 2026-12-02)
        detalle["r2_descartada"] = ("R2 vio porcentaje + verbo de cálculo, pero el clasificador dice "
                                    f"«{data['tipo']}» sin operación: es una pregunta conceptual")
        decision = None
    if decision is None and data and data["confianza"] >= min_confianza:   # paso 2
        via = "clasificador (corrige R2)" if "r2_descartada" in detalle else "clasificador"
        decision = Decision(data["tipo"], POLITICA[data["tipo"]], via, float(data["confianza"]))
    if decision is None:                                                   # paso 3
        decision = respaldo_palabras_clave(texto)
    if decision is None:                                                   # paso 4
        decision = Decision(TIPO_POR_DEFECTO, POLITICA[TIPO_POR_DEFECTO], "por defecto", 0.0)

    if decision.tipo == "calculo":
        decision.parametros = parametros_de_calculo(data)
    decision.detalle.update(detalle)
    return decision
