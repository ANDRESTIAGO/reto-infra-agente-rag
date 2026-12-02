"""Criterios automáticos de la comparación (C2, C3, C5): se prueban ANTES de medir."""
from app.tools import sla
from eval.compare_fewshot import aplica, c2_citacion, c3_herramienta, c5_idioma_extension

ETIQUETAS = {"[NIST SP 800-145, p. 6]", "[Google SRE Book cap. 4, § Indicators]"}


def test_c2_acepta_citas_validas_en_cada_vineta():
    texto = ("Un SLI es una medida del servicio [Google SRE Book cap. 4, § Indicators].\n"
             "• Elasticidad: se aprovisiona y libera [NIST SP 800-145, p. 6]\n"
             "• Medición: se mide el uso [NIST SP 800-145, p. 6]\n"
             "En resumen, ambos conceptos se complementan.")
    assert c2_citacion(texto, ETIQUETAS)[0]


def test_c2_rechaza_cita_inventada_vineta_sin_cita_y_contenido_sin_citas():
    assert not c2_citacion("Algo [NIST SP 800-145, p. 7].", ETIQUETAS)[0]
    assert not c2_citacion("• Uno [NIST SP 800-145, p. 6]\n• Dos sin cita", ETIQUETAS)[0]
    assert not c2_citacion("1. Paso sin cita", ETIQUETAS)[0]
    assert not c2_citacion("Una respuesta de contenido sin citas.", ETIQUETAS)[0]


def test_c2_acepta_declarar_que_no_hay_evidencia():
    assert c2_citacion("No encontré evidencia sobre esto en el corpus de la asignatura.", ETIQUETAS)[0]


def _herramienta(op, **params):
    return {"operacion": op, "entrada": params, "salida": sla.ejecutar(op, **params)}


def test_c3_exige_los_valores_y_acepta_coma_decimal():
    h = _herramienta("downtime_permitido", disponibilidad="99.9%", periodo="mes")
    assert c3_herramienta("Caída permitida: 43 min 48 s al mes con 99,9 % (mes = 730 h).", h)[0]
    assert not c3_herramienta("Caída permitida: unos 44 minutos con 99,9 %.", h)[0]


def test_c3_detecta_porcentajes_inventados_pero_acepta_el_complemento():
    h = _herramienta("serie", disponibilidades=["99.9%", "99.5%"])
    assert c3_herramienta("Total: 99.4005 % (99,9 % × 99,5 %); indisponible 0,5 %.", h)[0]
    assert not c3_herramienta("Total: 99.4005 %, mejor que un 99,99 % típico.", h)[0]


def test_c5_cuenta_palabras_e_idioma():
    assert c5_idioma_extension("La disponibilidad es la fracción del tiempo en que el servicio funciona.")[0]
    assert not c5_idioma_extension("Availability is the fraction of time that the service is up and running.")[0]
    assert not c5_idioma_extension("de " * 251)[0]


def test_criterios_aplicables_por_ruta():
    rag = {"decision": {"accion": "RAG"}, "evidencia": True, "herramienta": None}
    sin_ev = {"decision": {"accion": "RAG"}, "evidencia": False, "herramienta": None}
    calc = {"decision": {"accion": "HERRAMIENTA"}, "evidencia": None,
            "herramienta": _herramienta("paralelo", disponibilidades=["99%", "99%"])}
    directa = {"decision": {"accion": "DIRECTA"}, "evidencia": None, "herramienta": None}
    assert aplica(rag) == {"C1": True, "C2": True, "C3": False, "C4": True, "C5": True}
    assert aplica(sin_ev)["C2"] is False and aplica(sin_ev)["C4"] is True
    assert aplica(calc)["C3"] is True and aplica(calc)["C4"] is False
    assert aplica(directa) == {"C1": True, "C2": False, "C3": False, "C4": False, "C5": True}


def test_c3_acepta_porcentaje_sin_espacio():
    h = _herramienta("serie", disponibilidades=["99.9%", "99.5%"])
    assert c3_herramienta("Total: 99,4005% con 99,9% y 99,5%.", h)[0]
