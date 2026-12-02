"""Ciclo del agente — escrito desde cero. Una consulta entra y sale una respuesta con su traza.

    1. DECIDIR   -> tipo y acción (reglas propias, clasificador de respaldo, tabla de política)
    2. EJECUTAR  -> según la acción: recuperar fragmentos (RAG), calcular (herramienta) o nada
    3. GUARDAS   -> sin evidencia, datos faltantes o error de cálculo: respuesta fija, sin modelo
    4. REDACTAR  -> el modelo redacta con instrucciones del tipo + ejemplos del banco + contexto
    5. REGISTRAR -> la traza completa queda en traces/*.jsonl

Uso de prueba:
    python -m app.agent.core "¿Qué es un SLO?"
"""
import logging
import sys
import time
from dataclasses import dataclass

from app import config
from app.agent import fewshot, prompts
from app.agent.decision import decidir, faltantes
from app.agent.generator import etiqueta_cita, generar
from app.tools import sla
from app.tracing.trace import Traza, hash_chat

log = logging.getLogger("agente")


@dataclass
class Respuesta:
    texto: str
    traza: Traza


def responder(pregunta: str, chat_id=None, llm=None, recuperar=None, fewshot_mode: str | None = None,
              guardar_traza: bool = True) -> Respuesta:
    if llm is None:
        from app.llm.claude import ClaudeLLM
        llm = ClaudeLLM()
    if recuperar is None:
        from app.rag.retriever import retrieve as recuperar
    modo = fewshot_mode or config.FEWSHOT_MODE
    inicio = time.perf_counter()
    traza = Traza(pregunta, hash_chat(chat_id))

    # 1. DECIDIR
    decision = decidir(pregunta, llm, config.CLASSIFIER_MIN_CONFIDENCE)
    traza.decision = {"tipo": decision.tipo, "accion": decision.accion, "via": decision.via,
                      "confianza": decision.confianza, **decision.detalle}

    texto, contexto = None, {}

    # 2. EJECUTAR + 3. GUARDAS
    if decision.accion == "RAG":
        from app.rag.retriever import has_evidence
        hits = recuperar(pregunta)
        evidencia = has_evidence(hits, config.RAG_MIN_SCORE)
        traza.recuperacion = {
            "k": config.RAG_TOP_K, "umbral": config.RAG_MIN_SCORE, "evidencia": evidencia,
            "fragmentos": [{"chunk_id": h.chunk_id, "puntaje": round(h.score, 4), "cita": etiqueta_cita(h)}
                           for h in hits]}
        if evidencia:
            contexto["hits"] = hits
        else:
            texto = prompts.SIN_EVIDENCIA                       # guarda: no se usa conocimiento propio

    elif decision.accion == "HERRAMIENTA":
        operacion = decision.parametros.get("operacion", "ninguna")
        parametros = decision.parametros.get("parametros", {})
        faltan = faltantes(operacion, parametros)
        traza.herramienta = {"operacion": operacion, "entrada": parametros, "faltan": faltan}
        if faltan:
            texto = prompts.PEDIR_DATOS.format(faltan="; ".join(faltan))   # guarda: no inventar datos
        else:
            resultado = sla.ejecutar(operacion, **parametros)
            traza.herramienta["salida"] = resultado
            if resultado["ok"]:
                contexto["resultado_calculo"] = resultado
            else:
                texto = prompts.ERROR_CALCULO.format(error=resultado["error"])

    # 4. REDACTAR (solo si ninguna guarda respondió antes)
    if texto is None:
        operacion = (traza.herramienta or {}).get("operacion")
        ejemplos, detalle = fewshot.seleccionar_con_detalle(decision.tipo, pregunta, modo, operacion=operacion)
        traza.fewshot = {"modo": modo, **detalle}
        gen = generar(llm, pregunta, decision.tipo, ejemplos=ejemplos, **contexto)
        traza.generador = {"modelo": gen.model, "tokens_entrada": gen.input_tokens, "tokens_salida": gen.output_tokens,
                           "latencia_ms": gen.latency_ms, "stop_reason": gen.stop_reason, "error": gen.error}
        texto = gen.text if not gen.error and gen.text else prompts.ERROR_MODELO.format(error=gen.error or "vacía")
        if gen.stop_reason == "max_tokens" and not gen.error:
            texto += "\n\n(La respuesta se cortó por longitud; pídeme que la resuma.)"

    # 5. REGISTRAR
    traza.respuesta = texto
    traza.latencia_total_ms = int((time.perf_counter() - inicio) * 1000)
    if guardar_traza:
        try:
            traza.guardar()
        except OSError as exc:
            # Si el disco o los permisos fallan, el usuario igual recibe su respuesta;
            # el fallo queda en el registro del proceso para corregirlo.
            log.error("No se pudo guardar la traza %s: %s", traza.trace_id, exc)
    return Respuesta(texto, traza)


if __name__ == "__main__":
    pregunta = " ".join(sys.argv[1:]) or "Hola, ¿qué puedes hacer?"
    r = responder(pregunta)
    d = r.traza.decision
    print(f"[{d['via']}] tipo={d['tipo']} acción={d['accion']} confianza={d['confianza']}")
    if r.traza.recuperacion:
        print(f"evidencia={r.traza.recuperacion['evidencia']} "
              f"top={r.traza.recuperacion['fragmentos'][0]['cita'] if r.traza.recuperacion['fragmentos'] else '-'}")
    if r.traza.herramienta:
        print(f"herramienta={r.traza.herramienta}")
    if r.traza.generador:
        g = r.traza.generador
        print(f"tokens={g['tokens_entrada']}/{g['tokens_salida']} generador={g['latencia_ms']} ms")
    print(f"total={r.traza.latencia_total_ms} ms  traza={r.traza.trace_id}\n")
    print(r.texto)
