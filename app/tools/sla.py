"""Calculadora de disponibilidad y SLA (herramienta propia del agente).

Operaciones:
  1. downtime_permitido(disponibilidad, periodo)       -> caída máxima permitida
  2. disponibilidad_lograda(caida, periodo, objetivo)  -> % logrado y si cumple el SLA
  3. serie(disponibilidades)                           -> A = A1 · A2 · … · An
  4. paralelo(disponibilidades)                        -> A = 1 − (1−A1)(1−A2)…(1−An)
  5. desde_mttf_mttr(mttf, mttr)                       -> A = MTTF / (MTTF + MTTR)

Convenciones (decisión del 2026-11-30, iguales a las diapositivas del curso):
  - mes = 730 h (8 760 h / 12); se puede pedir un mes de 28 a 31 días.
  - año = 8 760 h (365 días).
  - Aritmética con Decimal para evitar errores de coma flotante.
Todas las entradas se validan; un dato inválido lanza SLAError con un mensaje en español.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation, getcontext

getcontext().prec = 28

HOURS_PER_PERIOD = {
    "dia": Decimal(24),
    "semana": Decimal(168),
    "mes": Decimal(730),          # 8 760 / 12 — convención del curso
    "trimestre": Decimal(2190),
    "anio": Decimal(8760),
}
PERIOD_ALIASES = {"día": "dia", "año": "anio", "ano": "anio", "year": "anio", "month": "mes",
                  "day": "dia", "week": "semana", "quarter": "trimestre"}
SECONDS_PER_UNIT = {"s": Decimal(1), "min": Decimal(60), "h": Decimal(3600), "d": Decimal(86400)}
UNIT_ALIASES = {"seg": "s", "segundos": "s", "minutos": "min", "m": "min", "horas": "h",
                "hora": "h", "dias": "d", "días": "d", "dia": "d", "día": "d"}
MAX_COMPONENTS = 50


class SLAError(ValueError):
    """Entrada inválida para la calculadora (mensaje pensado para el usuario final)."""


@dataclass
class Resultado:
    operacion: str
    valores: dict
    formula: str
    notas: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"operacion": self.operacion, "valores": self.valores,
                "formula": self.formula, "notas": self.notas}


# ── Validación y normalización de entradas ───────────────────────────────────
def _to_decimal(value, nombre: str) -> Decimal:
    if isinstance(value, bool):
        raise SLAError(f"'{nombre}' debe ser un número, no un valor lógico.")
    text = str(value).strip().replace("%", "").replace(",", ".")
    try:
        number = Decimal(text)
    except InvalidOperation:
        raise SLAError(f"'{nombre}' debe ser un número; recibí '{value}'.") from None
    if not number.is_finite():
        raise SLAError(f"'{nombre}' debe ser un número finito.")
    return number


def disponibilidad_a_fraccion(value, notas: list[str] | None = None) -> Decimal:
    """Acepta '99,95 %', 99.95 o 0.9995 y devuelve la fracción (0, 1].

    Regla para la ambigüedad: un valor ≤ 1 sin signo % se interpreta como fracción
    (0.999 = 99,9 %); un valor mayor que 1 se interpreta como porcentaje.
    """
    texto = str(value)
    numero = _to_decimal(value, "disponibilidad")
    es_porcentaje = "%" in texto or numero > 1
    fraccion = numero / 100 if es_porcentaje else numero
    if not es_porcentaje and notas is not None:
        notas.append(f"El valor {texto} se interpretó como fracción ({fraccion * 100}%).")
    if fraccion <= 0:
        raise SLAError("La disponibilidad debe ser mayor que 0 %.")
    if fraccion > 1:
        raise SLAError("La disponibilidad no puede superar el 100 %.")
    return fraccion


def horas_del_periodo(periodo: str = "mes", dias_mes: int | None = None) -> Decimal:
    clave = PERIOD_ALIASES.get(periodo.strip().lower(), periodo.strip().lower())
    if clave not in HOURS_PER_PERIOD:
        raise SLAError(f"Periodo desconocido '{periodo}'. Usa: dia, semana, mes, trimestre o anio.")
    if dias_mes is not None:
        if clave != "mes":
            raise SLAError("'dias_mes' solo aplica cuando el periodo es 'mes'.")
        if dias_mes not in (28, 29, 30, 31):
            raise SLAError("Un mes debe tener entre 28 y 31 días.")
        return Decimal(dias_mes * 24)
    return HOURS_PER_PERIOD[clave]


def a_segundos(cantidad, unidad: str) -> Decimal:
    clave = UNIT_ALIASES.get(unidad.strip().lower(), unidad.strip().lower())
    if clave not in SECONDS_PER_UNIT:
        raise SLAError(f"Unidad de tiempo desconocida '{unidad}'. Usa: s, min, h o d.")
    valor = _to_decimal(cantidad, "tiempo")
    if valor < 0:
        raise SLAError("Un tiempo no puede ser negativo.")
    return valor * SECONDS_PER_UNIT[clave]


def _lista_de_disponibilidades(valores, notas: list[str]) -> list[Decimal]:
    if not isinstance(valores, (list, tuple)) or not valores:
        raise SLAError("Indica al menos una disponibilidad de componente.")
    if len(valores) > MAX_COMPONENTS:
        raise SLAError(f"Máximo {MAX_COMPONENTS} componentes por cálculo.")
    return [disponibilidad_a_fraccion(v, notas) for v in valores]


# ── Formato de salida ────────────────────────────────────────────────────────
def pct(fraccion: Decimal, decimales: int = 4) -> str:
    return f"{fraccion * 100:.{decimales}f}".rstrip("0").rstrip(".") + " %"


def duracion_legible(segundos: Decimal) -> str:
    total = int(segundos.quantize(Decimal(1)))
    dias, resto = divmod(total, 86400)
    horas, resto = divmod(resto, 3600)
    minutos, seg = divmod(resto, 60)
    partes = [f"{dias} d"] * bool(dias) + [f"{horas} h"] * bool(horas) + [f"{minutos} min"] * bool(minutos)
    if seg or not partes:
        partes.append(f"{seg} s")
    return " ".join(partes)


def nueves(fraccion: Decimal) -> float:
    """Número de nueves: 99,9 % -> 3.0; 100 % -> infinito."""
    return math.inf if fraccion == 1 else round(-math.log10(float(1 - fraccion)), 2)


# ── Operaciones ──────────────────────────────────────────────────────────────
def downtime_permitido(disponibilidad, periodo: str = "mes", dias_mes: int | None = None) -> Resultado:
    notas: list[str] = []
    a = disponibilidad_a_fraccion(disponibilidad, notas)
    horas = horas_del_periodo(periodo, dias_mes)
    caida_s = (1 - a) * horas * 3600
    if a == 1:
        notas.append("Con 100 % de disponibilidad no se permite ninguna caída.")
    return Resultado(
        "downtime_permitido",
        {"disponibilidad": pct(a), "periodo": periodo, "horas_periodo": str(horas),
         "caida_segundos": float(round(caida_s, 1)), "caida_minutos": float(round(caida_s / 60, 2)),
         "caida_horas": float(round(caida_s / 3600, 4)), "caida_legible": duracion_legible(caida_s),
         "nueves": nueves(a)},
        f"caída = (1 − {a}) × {horas} h", notas)


def disponibilidad_lograda(caida, unidad: str = "min", periodo: str = "mes",
                           objetivo=None, dias_mes: int | None = None) -> Resultado:
    notas: list[str] = []
    caida_s = a_segundos(caida, unidad)
    periodo_s = horas_del_periodo(periodo, dias_mes) * 3600
    if caida_s > periodo_s:
        raise SLAError("La caída no puede ser mayor que la duración del periodo.")
    a = 1 - caida_s / periodo_s
    valores = {"disponibilidad": pct(a), "fraccion": float(round(a, 8)), "periodo": periodo,
               "caida_legible": duracion_legible(caida_s), "nueves": nueves(a)}
    if objetivo is not None:
        meta = disponibilidad_a_fraccion(objetivo, notas)
        valores.update({"objetivo": pct(meta), "cumple_sla": a >= meta})
    return Resultado("disponibilidad_lograda", valores, "A = 1 − caída / duración del periodo", notas)


def serie(disponibilidades) -> Resultado:
    notas: list[str] = []
    lista = _lista_de_disponibilidades(disponibilidades, notas)
    total = Decimal(1)
    for a in lista:
        total *= a
    if len(lista) == 1:
        notas.append("Con un solo componente la disponibilidad total es la del componente.")
    return Resultado("serie", {"componentes": [pct(a) for a in lista], "disponibilidad_total": pct(total),
                               "fraccion": float(round(total, 8)), "nueves": nueves(total)},
                     "A = A1 × A2 × … × An", notas)


def paralelo(disponibilidades) -> Resultado:
    notas: list[str] = []
    lista = _lista_de_disponibilidades(disponibilidades, notas)
    prob_todos_fallan = Decimal(1)
    for a in lista:
        prob_todos_fallan *= (1 - a)
    total = 1 - prob_todos_fallan
    notas.append("Supone componentes independientes: basta con que uno funcione.")
    return Resultado("paralelo", {"componentes": [pct(a) for a in lista], "disponibilidad_total": pct(total, 6),
                                  "fraccion": float(round(total, 10)), "nueves": nueves(total)},
                     "A = 1 − (1 − A1) × (1 − A2) × … × (1 − An)", notas)


def desde_mttf_mttr(mttf, mttr, unidad_mttf: str = "h", unidad_mttr: str = "h") -> Resultado:
    f = a_segundos(mttf, unidad_mttf)
    r = a_segundos(mttr, unidad_mttr)
    if f == 0:
        raise SLAError("El MTTF debe ser mayor que 0.")
    a = f / (f + r)
    return Resultado("desde_mttf_mttr", {"mttf": f"{mttf} {unidad_mttf}", "mttr": f"{mttr} {unidad_mttr}",
                                         "disponibilidad": pct(a), "fraccion": float(round(a, 8)),
                                         "nueves": nueves(a)},
                     "A = MTTF / (MTTF + MTTR)", [])


OPERACIONES = {
    "downtime_permitido": downtime_permitido,
    "disponibilidad_lograda": disponibilidad_lograda,
    "serie": serie,
    "paralelo": paralelo,
    "desde_mttf_mttr": desde_mttf_mttr,
}


def ejecutar(operacion: str, **parametros) -> dict:
    """Punto de entrada único para el agente: valida la operación y sus parámetros.

    Devuelve {"ok": True, ...resultado} o {"ok": False, "error": mensaje}; nunca lanza excepciones.
    """
    funcion = OPERACIONES.get(operacion)
    if funcion is None:
        return {"ok": False, "error": f"Operación desconocida '{operacion}'. "
                                      f"Disponibles: {', '.join(OPERACIONES)}."}
    try:
        return {"ok": True, **funcion(**parametros).to_dict()}
    except SLAError as exc:
        return {"ok": False, "error": str(exc)}
    except TypeError:
        return {"ok": False, "error": f"Faltan o sobran parámetros para '{operacion}'."}


_NUMERO = re.compile(r"\d+(?:[.,]\d+)?\s*%?")


def extraer_porcentajes(texto: str) -> list[str]:
    """Extrae valores con '%' de un mensaje (lo usa la lógica de decisión para reglas simples)."""
    return [m.group().replace(" ", "") for m in _NUMERO.finditer(texto) if "%" in m.group()]
