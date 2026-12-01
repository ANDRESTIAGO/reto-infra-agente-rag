"""Pruebas de la calculadora SLA: valores de la clase y de las fuentes, y casos límite."""
import pytest

from app.tools import sla
from app.tools.sla import SLAError


# ── Valores de referencia (diapositivas del curso y corpus) ──────────────────
@pytest.mark.parametrize("disp,periodo,minutos", [
    ("99,95 %", "mes", 21.9),     # diapositiva Módulo 2: ~21,9 min/mes
    ("99,9 %", "mes", 43.8),      # ~43,8 min/mes
    ("99,99 %", "anio", 52.56),   # SRE Book cap. 3: 52,56 min/año
    ("99,999 %", "anio", 5.26),   # ~5,3 min/año
])
def test_downtime_coincide_con_la_clase(disp, periodo, minutos):
    assert sla.downtime_permitido(disp, periodo).valores["caida_minutos"] == pytest.approx(minutos, abs=0.01)


def test_mes_de_31_dias_como_parametro():
    r = sla.downtime_permitido("99,9 %", "mes", dias_mes=31)
    assert r.valores["caida_minutos"] == pytest.approx(44.64)


def test_serie_ejemplo_de_la_clase():
    # Diapositiva: 0,9999 × 0,9995 × 0,9990 × 0,9950 = 0,9934 → 99,34 %
    r = sla.serie(["99,99", "99,95", "99,90", "99,50"])
    assert r.valores["fraccion"] == pytest.approx(0.9934, abs=1e-4)


def test_serie_pregunta_de_comparacion_c07():
    assert sla.serie(["99,9", "99,95", "99,99"]).valores["fraccion"] == pytest.approx(0.998401, abs=1e-6)


def test_paralelo_ejemplo_aws():
    # AWS Reliability Pillar: dos componentes de 99,9 % → 99,9999 %
    assert sla.paralelo(["99,9", "99,9"]).valores["fraccion"] == pytest.approx(0.999999, abs=1e-9)


def test_mttf_mttr_ejemplo_aws():
    # AWS: MTBF 150 días y MTTR 1 hora → 99,97 %
    r = sla.desde_mttf_mttr(150, 1, unidad_mttf="d", unidad_mttr="h")
    assert r.valores["fraccion"] == pytest.approx(0.99972, abs=1e-5)


def test_disponibilidad_lograda_y_cumplimiento():
    r = sla.disponibilidad_lograda(30, "min", "mes", objetivo="99,9 %")
    assert r.valores["cumple_sla"] is True           # 30 min < 43,8 min permitidos
    r = sla.disponibilidad_lograda(1, "h", "mes", objetivo="99,9 %")
    assert r.valores["cumple_sla"] is False


# ── Normalización de entradas ────────────────────────────────────────────────
@pytest.mark.parametrize("entrada,esperado", [
    ("99,95 %", "0.9995"), ("99.95", "0.9995"), (99.95, "0.9995"), ("0.9995", "0.9995"), ("100%", "1"),
])
def test_formatos_de_disponibilidad(entrada, esperado):
    assert sla.disponibilidad_a_fraccion(entrada) == sla.Decimal(esperado)


def test_fraccion_queda_anotada():
    r = sla.downtime_permitido("0.999", "mes")
    assert any("fracción" in n for n in r.notas)


# ── Casos límite: deben fallar con un mensaje claro ──────────────────────────
@pytest.mark.parametrize("valor", ["0", "-5", "0 %", "101 %", "abc", "nan", "inf", True])
def test_disponibilidades_invalidas(valor):
    with pytest.raises(SLAError):
        sla.disponibilidad_a_fraccion(valor)


def test_cien_por_ciento_no_permite_caida():
    r = sla.downtime_permitido("100 %", "anio")
    assert r.valores["caida_segundos"] == 0
    assert r.notas


def test_caida_mayor_que_el_periodo():
    with pytest.raises(SLAError):
        sla.disponibilidad_lograda(800, "h", "mes")


def test_caida_negativa():
    with pytest.raises(SLAError):
        sla.disponibilidad_lograda(-1, "min", "mes")


@pytest.mark.parametrize("periodo,dias", [("siglo", None), ("anio", 30), ("mes", 32)])
def test_periodos_invalidos(periodo, dias):
    with pytest.raises(SLAError):
        sla.horas_del_periodo(periodo, dias)


def test_unidad_invalida():
    with pytest.raises(SLAError):
        sla.a_segundos(5, "lustros")


def test_lista_vacia_y_demasiados_componentes():
    with pytest.raises(SLAError):
        sla.serie([])
    with pytest.raises(SLAError):
        sla.paralelo(["99,9"] * 51)


def test_un_solo_componente():
    r = sla.serie(["99,9"])
    assert r.valores["fraccion"] == pytest.approx(0.999)
    assert r.notas


def test_mttf_cero():
    with pytest.raises(SLAError):
        sla.desde_mttf_mttr(0, 1)


def test_mttr_cero_da_cien_por_ciento():
    assert sla.desde_mttf_mttr(100, 0).valores["fraccion"] == 1


# ── Punto de entrada del agente: nunca lanza excepciones ─────────────────────
def test_ejecutar_ok():
    r = sla.ejecutar("downtime_permitido", disponibilidad="99,95 %", periodo="mes")
    assert r["ok"] and r["valores"]["caida_minutos"] == pytest.approx(21.9)


def test_ejecutar_operacion_desconocida():
    assert sla.ejecutar("teletransportar")["ok"] is False


def test_ejecutar_parametro_faltante():
    r = sla.ejecutar("downtime_permitido", periodo="anio")      # falta la disponibilidad (caso C08)
    assert r["ok"] is False and "parámetros" in r["error"]


def test_ejecutar_valor_invalido():
    r = sla.ejecutar("serie", disponibilidades=["99,9", "150 %"])
    assert r["ok"] is False and "100 %" in r["error"]


def test_extraer_porcentajes():
    assert sla.extraer_porcentajes("SLA de 99,95 % y otro de 99.9%") == ["99,95%", "99.9%"]


def test_duracion_legible():
    assert sla.duracion_legible(sla.Decimal(1314)) == "21 min 54 s"
