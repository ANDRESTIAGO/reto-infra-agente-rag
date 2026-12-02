"""Selector few-shot por clasificación (decisión 17: tipo + tema). No usa la API ni el corpus."""
from app import config
from app.agent import fewshot

TIPOS = ["definicion", "comparacion", "procedimiento", "calculo", "saludo_meta", "fuera_dominio"]


def test_detecta_temas_por_palabras_clave():
    assert fewshot.detectar_temas("¿Qué es un SLO?") == ["sre"]
    assert "balanceo" in fewshot.detectar_temas("¿Cómo elige backend un balanceador?")
    assert "continuidad" in fewshot.detectar_temas("RTO frente a RPO")
    assert "autenticación" in fewshot.detectar_temas("Explica AAL2")
    assert fewshot.detectar_temas("¿Cuál es la capital de Francia?") == []


def test_siglas_cortas_no_coinciden_dentro_de_otras_palabras():
    assert "observabilidad" not in fewshot.detectar_temas("explícame la lógica del agente")   # «log»
    assert "sistemas distribuidos" not in fewshot.detectar_temas("capacidad del servidor")    # «cap»
    assert "observabilidad" in fewshot.detectar_temas("¿Qué guardan los logs?")


def test_siempre_respeta_el_tipo_y_k():
    for tipo in TIPOS:
        elegidos = fewshot.seleccionar(tipo, "¿Qué es un SLO?", "classification")
        assert 0 < len(elegidos) <= config.FEWSHOT_K
        assert all(e["tipo"] == tipo for e in elegidos)


def test_prefiere_ejemplos_del_tema_detectado():
    elegidos, detalle = fewshot.seleccionar_con_detalle("procedimiento", "¿Cómo funciona el handshake de TLS?",
                                                        "classification")
    assert detalle["temas_detectados"] == ["tls"]
    assert elegidos[0]["tema"] == "tls"
    assert detalle["ejemplos"][0]["coincide_tema"] is True


def test_en_calculo_el_tema_es_la_operacion():
    elegidos = fewshot.seleccionar("calculo", "dos nodos redundantes", "classification", operacion="paralelo")
    assert [e["calculo"]["operacion"] for e in elegidos] == ["paralelo"] * len(elegidos)
    elegidos = fewshot.seleccionar("calculo", "MTTF y MTTR", "classification", operacion="desde_mttf_mttr")
    assert all(e["calculo"]["operacion"] == "desde_mttf_mttr" for e in elegidos)


def test_los_ejemplos_varian_segun_la_pregunta():
    """Requisito de la Ruta 2: no siempre los mismos ejemplos para un tipo (eso sería un prompt fijo)."""
    preguntas = ["¿Qué es un SLO?", "¿Qué es el hashing consistente?", "¿Qué es un PEP?", "¿Qué es AAL2?"]
    conjuntos = {tuple(e["id"] for e in fewshot.seleccionar("definicion", p, "classification")) for p in preguntas}
    assert len(conjuntos) == len(preguntas)
    # También sin tema detectado (saludos): la rotación por hash cambia la elección.
    saludos = ["Hola", "Buenas tardes", "Qué más", "Holi", "Hey"]
    conjuntos = {tuple(e["id"] for e in fewshot.seleccionar("saludo_meta", s, "classification")) for s in saludos}
    assert len(conjuntos) > 1


def test_es_reproducible():
    a = fewshot.seleccionar("fuera_dominio", "¿Qué receta me recomiendas?", "classification")
    b = fewshot.seleccionar("fuera_dominio", "¿Qué receta me recomiendas?", "classification")
    assert [e["id"] for e in a] == [e["id"] for e in b]


def test_modo_off_y_detalle_para_la_traza():
    assert fewshot.seleccionar_con_detalle("definicion", "x", "off") == ([], {"criterio": "sin ejemplos"})
    _, detalle = fewshot.seleccionar_con_detalle("definicion", "¿Qué es un SLI?", "classification")
    assert detalle["criterio"] == "clasificacion: tipo + tema"
    assert set(detalle["ejemplos"][0]) == {"id", "tema", "coincide_tema", "palabras_comunes"}
