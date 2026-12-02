"""Banco de ejemplos (Ruta 2): formato, citas reales, cálculos exactos y uso en el prompt.

La revisión de fuga contra la evaluación (embeddings) se corre aparte con scripts/check_bank.py.
"""
import pytest

from app import config
from app.agent import fewshot
from app.agent.decision import TIPOS
from app.agent.generator import construir_mensaje
from scripts.check_bank import MIN_POR_TIPO, cargar_banco, etiquetas_del_corpus, verificar

necesita_indice = pytest.mark.skipif(not config.CHUNKS_FILE.exists(),
                                     reason="falta data/index/chunks.jsonl (correr app.rag.ingest)")


def test_banco_tiene_todos_los_tipos_y_el_minimo():
    ejemplos, errores = cargar_banco()
    assert not errores
    assert len(ejemplos) >= 100
    for tipo in TIPOS:
        assert sum(e["tipo"] == tipo for e in ejemplos) >= MIN_POR_TIPO, tipo


@necesita_indice
def test_banco_pasa_formato_citas_y_calculos():
    ejemplos, _ = cargar_banco()
    assert verificar(ejemplos, etiquetas_del_corpus()) == []


def test_verificar_detecta_cita_inventada_y_calculo_alterado():
    etiquetas = {"doc|p. 1|0": "[Doc, p. 1]"}
    malos = [
        {"_archivo": "definicion", "id": "x1", "tipo": "definicion", "tema": "t", "pregunta": "¿?",
         "respuesta": "Algo [Doc, p. 2].", "fuentes": ["doc|p. 1|0"]},
        {"_archivo": "calculo", "id": "x2", "tipo": "calculo", "tema": "t", "pregunta": "¿?",
         "respuesta": "Disponibilidad total: 99.0 %. A = A1 × A2 × … × An",
         "calculo": {"operacion": "serie", "parametros": {"disponibilidades": ["99.9%", "99.9%"]}}},
    ]
    errores = "\n".join(verificar(malos, etiquetas))
    assert "no corresponde a ninguna de sus fuentes" in errores
    assert "no reproduce el valor «99.8001 %»" in errores


def test_seleccion_por_clasificacion_devuelve_ejemplos_del_mismo_tipo():
    for tipo in TIPOS:
        elegidos = fewshot.seleccionar(tipo, "pregunta cualquiera", "classification")
        assert 0 < len(elegidos) <= config.FEWSHOT_K
        assert all(e["tipo"] == tipo for e in elegidos)
    assert fewshot.seleccionar("definicion", "x", "off") == []


def test_los_ejemplos_entran_al_mensaje_del_modelo():
    ejemplos = fewshot.seleccionar("calculo", "x", "classification")
    mensaje = construir_mensaje("¿Cuánto es?", "calculo", ejemplos=ejemplos)
    assert "EJEMPLOS RESUELTOS" in mensaje
    assert ejemplos[0]["respuesta"] in mensaje
    assert "EJEMPLOS RESUELTOS" not in construir_mensaje("¿Cuánto es?", "calculo", ejemplos=[])


def test_numeros_detecta_el_mismo_calculo_con_otra_redaccion():
    from scripts.check_bank import numeros
    assert numeros("Tres servicios de 99,9 %, 99,95 % y 99,99 %") == numeros("al 99.99 %, 99.95 % y 99.9 %")
    assert numeros("SLA de 99,95 % al mes") != numeros("SLO de 99.8 % al mes")
    assert numeros("99.50 %") == numeros("99,5%")
