"""Pruebas del ciclo del agente SIN llamar a la API (modelo y buscador simulados)."""
from dataclasses import dataclass

import pytest

from app.agent import core, decision
from app.llm.claude import LLMResult


@dataclass
class FakeHit:
    score: float
    chunk_id: str = "nist-sp800-145|p. 6|0"
    doc_id: str = "nist-sp800-145"
    page: int | None = 6
    section: str | None = None
    citation: str = "NIST SP 800-145 — The NIST Definition of Cloud Computing — p. 6"
    text: str = "Rapid elasticity. Capabilities can be elastically provisioned and released..."
    url: str = "https://example.org"


class FakeLLM:
    """Simula a Haiku: devuelve una clasificación fija y registra cuántas veces se llamó."""

    def __init__(self, clasificacion: dict | None = None, falla: bool = False):
        self.clasificacion, self.falla, self.llamadas = clasificacion, falla, []

    def complete(self, system, user, schema=None, max_tokens=0):
        self.llamadas.append("clasificador" if schema else "generador")
        if self.falla:
            return LLMResult("", error="sin conexión con la API")
        if schema:
            return LLMResult("{}", data=self.clasificacion, input_tokens=10, output_tokens=5)
        return LLMResult("respuesta redactada [NIST SP 800-145, p. 6]", input_tokens=100, output_tokens=40)


def clasif(tipo, confianza=0.9, operacion="ninguna", **campos):
    base = {k: None for k in decision.CLASIFICADOR_ESQUEMA["required"]}
    base.update({"tipo": tipo, "confianza": confianza, "operacion": operacion, "disponibilidades": []})
    base.update(campos)
    return base


def correr(pregunta, llm, score=0.85):
    return core.responder(pregunta, llm=llm, recuperar=lambda q: [FakeHit(score)],
                          fewshot_mode="off", guardar_traza=False)


# ── Reglas ───────────────────────────────────────────────────────────────────
def test_r1_saludo_no_llama_al_clasificador():
    llm = FakeLLM()
    r = correr("Hola", llm)
    assert r.traza.decision["via"] == "regla R1" and r.traza.decision["accion"] == "DIRECTA"
    assert llm.llamadas == ["generador"]


def test_saludo_con_pregunta_real_no_es_saludo():
    assert decision.aplicar_reglas("hola, ¿qué es un SLO y para qué se usa?") is None


def test_r2_calculo_con_parametros_extraidos():
    llm = FakeLLM(clasif("calculo", operacion="downtime_permitido", disponibilidad="99,95 %", periodo="mes"))
    r = correr("¿Cuántos minutos de caída permite un SLA de 99,95 % al mes?", llm)
    assert r.traza.decision["via"] == "regla R2"
    assert r.traza.herramienta["salida"]["valores"]["caida_minutos"] == pytest.approx(21.9)


def test_porcentaje_sin_verbo_de_calculo_no_dispara_r2():
    assert decision.aplicar_reglas("¿Qué significa 99,99 % de disponibilidad?") is None


# ── Guardas ──────────────────────────────────────────────────────────────────
def test_calculo_con_dato_faltante_pide_el_dato():
    llm = FakeLLM(clasif("calculo", operacion="downtime_permitido", periodo="anio"))
    r = correr("¿Cuánto tiempo de caída me permite mi SLA en un año?", llm)
    assert "porcentaje de disponibilidad" in r.texto
    assert "generador" not in llm.llamadas


def test_rag_sin_evidencia_no_llama_al_generador():
    llm = FakeLLM(clasif("definicion"))
    r = correr("¿Qué es un switch de capa 3?", llm, score=0.70)
    assert r.texto.startswith("No encontré evidencia")
    assert llm.llamadas == ["clasificador"]


def test_rag_con_evidencia_registra_fragmentos_y_cita():
    llm = FakeLLM(clasif("definicion"))
    r = correr("¿Qué es la elasticidad rápida?", llm)
    frag = r.traza.recuperacion["fragmentos"][0]
    assert frag["cita"] == "[NIST SP 800-145, p. 6]" and r.traza.recuperacion["evidencia"]


def test_fuera_de_dominio_se_rechaza():
    llm = FakeLLM(clasif("fuera_dominio"))
    assert correr("¿Quién ganó el mundial?", llm).traza.decision["accion"] == "RECHAZO"


# ── Respaldo cuando el clasificador no responde ──────────────────────────────
def test_api_caida_usa_palabras_clave():
    r = correr("¿Qué diferencia hay entre RTO y RPO en recuperación?", FakeLLM(falla=True))
    assert r.traza.decision["via"] == "palabras clave" and r.traza.decision["tipo"] == "comparacion"


def test_confianza_baja_y_sin_pistas_va_a_rag_por_defecto():
    r = correr("¿Y lo otro?", FakeLLM(clasif("procedimiento", confianza=0.3)))
    assert r.traza.decision["via"] == "por defecto" and r.traza.decision["accion"] == "RAG"


def test_error_del_modelo_al_redactar_da_mensaje_claro():
    r = correr("Hola", FakeLLM(falla=True))
    assert "problema técnico" in r.texto


# ── Robustez del registro ────────────────────────────────────────────────────
def test_fallo_al_guardar_traza_no_bloquea_la_respuesta(monkeypatch, caplog):
    """Caso real del VPS: carpeta traces/ creada por Docker como root → PermissionError."""
    def sin_permiso(self):
        raise PermissionError(13, "Permission denied", "/app/traces/trazas.jsonl")

    monkeypatch.setattr(core.Traza, "guardar", sin_permiso)
    llm = FakeLLM(clasif("definicion"))
    r = core.responder("¿Qué es la elasticidad rápida?", llm=llm, recuperar=lambda q: [FakeHit(0.85)],
                       fewshot_mode="off", guardar_traza=True)
    assert r.texto.startswith("respuesta redactada")
    assert "No se pudo guardar la traza" in caplog.text


# ── Few-shot en el ciclo completo ────────────────────────────────────────────
def test_traza_registra_ejemplos_por_tipo_y_tema():
    llm = FakeLLM(clasif("definicion"))
    r = core.responder("¿Qué es la elasticidad en la nube?", llm=llm, recuperar=lambda q: [FakeHit(0.85)],
                       fewshot_mode="classification", guardar_traza=False)
    fs = r.traza.fewshot
    assert fs["modo"] == "classification" and fs["criterio"] == "clasificacion: tipo + tema"
    assert fs["temas_detectados"] == ["nube"]
    assert fs["ejemplos"][0]["id"].startswith("def-") and fs["ejemplos"][0]["coincide_tema"] is True


def test_calculo_elige_ejemplos_de_la_misma_operacion():
    llm = FakeLLM(clasif("calculo", operacion="serie", disponibilidades=["99.9%", "99.5%"]))
    r = core.responder("Calcula la disponibilidad en serie de 99,9 % y 99,5 %", llm=llm,
                       recuperar=lambda q: [], fewshot_mode="classification", guardar_traza=False)
    assert r.traza.herramienta["operacion"] == "serie" and r.traza.herramienta["salida"]["ok"]
    assert r.traza.fewshot["temas_detectados"] == ["serie"]
    assert all(e["tema"] == "serie" and e["coincide_tema"] for e in r.traza.fewshot["ejemplos"])


# ── Corrección de R2 (decisión incorrecta documentada en docs/trazas/) ───────
def test_r2_se_descarta_si_el_clasificador_dice_que_es_conceptual():
    llm = FakeLLM(clasif("definicion", confianza=0.8))
    r = correr("¿Qué pasa si no se cumple un SLO de 99,9 %?", llm)
    assert r.traza.decision["via"] == "clasificador (corrige R2)"
    assert r.traza.decision["accion"] == "RAG" and "r2_descartada" in r.traza.decision
    assert r.traza.herramienta is None


def test_r2_se_mantiene_si_el_clasificador_ve_una_operacion_o_duda():
    # el clasificador se equivoca de tipo pero sí ve una operación: manda la herramienta
    llm = FakeLLM(clasif("definicion", 0.9, operacion="downtime_permitido", disponibilidad="99,9 %", periodo="mes"))
    assert correr("¿Cuántos minutos de caída permite 99,9 % al mes?", llm).traza.decision["via"] == "regla R2"
    # confianza baja: no basta para vetar la regla
    llm = FakeLLM(clasif("definicion", 0.3))
    assert correr("¿Qué pasa si no se cumple un SLO de 99,9 %?", llm).traza.decision["via"] == "regla R2"
