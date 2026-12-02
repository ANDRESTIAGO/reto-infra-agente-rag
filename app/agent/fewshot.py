"""Selección de ejemplos del banco (few-shot dinámico).

Criterio por defecto (requisito de la Ruta 2): POR CLASIFICACIÓN (decisión 17: tipo + tema).

    1. TIPO   -> solo se consideran los ejemplos del tipo que decidió la lógica de decisión
                 (definicion, comparacion, procedimiento, calculo, saludo_meta, fuera_dominio).
    2. TEMA   -> dentro del tipo, se detectan los temas de la pregunta con la tabla TEMAS
                 (palabras clave escritas a mano) y se prefieren los ejemplos de esos temas.
                 En cálculo, el «tema» es la operación de la calculadora que eligió la decisión
                 (downtime_permitido, serie, paralelo…), porque los 20 ejemplos son de disponibilidad.
    3. PALABRAS EN COMÚN -> desempata contando palabras de contenido compartidas con la
                 pregunta del ejemplo (sin tildes, sin palabras vacías). No usa embeddings.
    4. ROTACIÓN -> si aún hay empate, el orden lo fija un hash CRC32 de la pregunta: es
                 reproducible (la misma pregunta elige siempre los mismos ejemplos) y evita que
                 el tipo use siempre los mismos tres.

Así los ejemplos varían según la pregunta, y cada elección se puede explicar con la traza
(`detalle`): temas detectados y, por ejemplo elegido, su tema, si coincidió y cuántas palabras comparte.
"""
import json
import re
import unicodedata
import zlib

from app import config

# Palabras clave por tema (sin tildes, en minúsculas). Se buscan como prefijo de palabra,
# así «balance» cubre balanceo, balanceador, balancear.
TEMAS: dict[str, tuple[str, ...]] = {
    "nube": ("nube", "cloud", "saas", "paas", "iaas", "nist 800-145", "elasticidad", "multiinquilino",
             "autoservicio", "servicio medido", "resource pooling", "agrupacion de recursos", "hibrida",
             "comunitaria", "nube privada", "nube publica"),
    "balanceo": ("balance", "round robin", "least", "weighted", "backend", "vip", "subsetting",
                 "hashing consistente", "health check", "l4", "l7", "dns", "maglev"),
    "sre": ("sli", "slo", "sla", "error budget", "presupuesto de error", "presupuesto de errores",
            "nivel de servicio", "toil", "sre", "confiabilidad", "fiabilidad"),
    "monitoreo": ("monitore", "monitoriz", "alerta", "señales doradas", "senales doradas", "latencia",
                  "percentil", "sintoma", "dashboard", "panel"),
    "observabilidad": ("observabilidad", "traza", "traceparent", "tracestate", "trace-id", "trace id",
                       "span", "log", "metrica", "w3c", "telemetria", "opentelemetry"),
    "continuidad": ("contingencia", "continuidad", "recuperacion", "desastre", "rto", "rpo", "respaldo",
                    "backup", "sitio frio", "sitio caliente", "sitio templado", "sitio espejo", "bia",
                    "impacto en el negocio", "ejercicio de mesa", "incremental", "diferencial"),
    "zero trust": ("zero trust", "confianza cero", "pep", "pdp", "policy engine", "motor de politicas",
                   "gateway", "enclave", "portal de recursos", "800-207", "confianza implicita"),
    "autenticación": ("autentic", "aal", "phishing", "contrasena", "password", "mfa", "multifactor",
                      "autenticador", "800-63", "credencial", "look-up secret", "secreto de consulta",
                      "passkey", "oauth", "jwt", "autoriz"),
    "tls": ("tls", "handshake", "certificado", "cifrado", "https", "clave", "rfc 8446"),
    "sistemas distribuidos": ("distribuid", "bizantin", "lamport", "reloj", "consenso", "cap", "crash",
                              "detector de fallas", "falacia", "broadcast", "particion", "replicacion",
                              "sincron", "concurrencia"),
    "arquitectura": ("adr", "nygard", "c4", "diagrama", "arquitectura", "documentacion", "runbook",
                     "playbook", "decision de arquitectura"),
    "disponibilidad": ("disponibilidad", "nueves", "redundan", "mttf", "mttr", "tolerancia a fallos",
                       "alta disponibilidad", "dependencia"),
}

PALABRAS_VACIAS = {
    "que", "cual", "cuales", "como", "cuando", "donde", "quien", "por", "para", "con", "sin", "una", "uno",
    "unos", "unas", "los", "las", "del", "al", "el", "la", "de", "en", "es", "son", "se", "su", "sus", "lo",
    "y", "o", "u", "a", "e", "un", "mi", "me", "te", "tu", "le", "les", "nos", "este", "esta", "estos",
    "estas", "ese", "esa", "hay", "entre", "sobre", "segun", "mas", "muy", "pero", "si", "no", "ya", "cada",
    "explicame", "explica", "define", "dime", "puedes", "diferencia", "diferencias", "frente", "vs",
    "versus", "significa", "consiste", "hace", "sirve",
}


def normalizar(texto: str) -> str:
    """Minúsculas y sin tildes (la ñ se conserva) para comparar palabras clave."""
    texto = texto.lower().replace("ñ", "\0")
    texto = "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")
    return texto.replace("\0", "ñ")


def palabras(texto: str) -> set[str]:
    """Palabras de contenido: ≥ 3 caracteres, sin palabras vacías y sin la «s» final del plural."""
    salida = set()
    for p in re.findall(r"[a-zñ0-9]+", normalizar(texto)):
        if len(p) < 3 or p in PALABRAS_VACIAS:
            continue
        salida.add(p[:-1] if len(p) > 4 and p.endswith("s") else p)
    return salida


def _patron(clave: str) -> str:
    """Las claves largas valen como prefijo («balance» → balanceador); las siglas cortas deben ser
    palabra completa, con plural o número opcional («sli», «slis», «aal2»), para que «log» no
    coincida con «lógica» ni «cap» con «capacidad»."""
    base = r"(?<![a-zñ0-9])" + re.escape(normalizar(clave))
    return base + r"s?\d*(?![a-zñ])" if len(clave) <= 4 else base


def detectar_temas(pregunta: str) -> list[str]:
    """Temas cuya lista de palabras clave aparece en la pregunta."""
    texto = re.sub(r"[^a-zñ0-9\- ]", " ", normalizar(pregunta))
    return [tema for tema, claves in TEMAS.items() if any(re.search(_patron(c), texto) for c in claves)]


def cargar_banco() -> dict[str, list[dict]]:
    banco: dict[str, list[dict]] = {}
    if not config.BANK_DIR.exists():
        return banco
    for archivo in sorted(config.BANK_DIR.glob("*.jsonl")):
        for linea in archivo.read_text(encoding="utf-8").splitlines():
            if linea.strip():
                ejemplo = json.loads(linea)
                banco.setdefault(ejemplo["tipo"], []).append(ejemplo)
    return banco


def _tema_del_ejemplo(ejemplo: dict) -> str:
    """En cálculo el tema útil es la operación; en el resto, el campo `tema`."""
    if ejemplo.get("tipo") == "calculo":
        return (ejemplo.get("calculo") or {}).get("operacion", "")
    return ejemplo.get("tema", "")


def seleccionar_con_detalle(tipo: str, pregunta: str, modo: str = config.FEWSHOT_MODE,
                            k: int = config.FEWSHOT_K, operacion: str | None = None) -> tuple[list[dict], dict]:
    """Devuelve (ejemplos elegidos, detalle para la traza)."""
    if modo == "off":
        return [], {"criterio": "sin ejemplos"}
    if modo != "classification":
        return [], {"criterio": f"modo «{modo}» no implementado"}   # "similarity" se implementa en F8 (opcional)

    candidatos = cargar_banco().get(tipo, [])                                    # 1. TIPO
    if tipo == "calculo":
        buscados = [operacion] if operacion and operacion != "ninguna" else []   # 2. TEMA = operación
    else:
        buscados = detectar_temas(pregunta)                                       # 2. TEMA por palabras clave
    propias = palabras(pregunta)
    giro = zlib.crc32(normalizar(pregunta).encode("utf-8"))

    puntuados = []
    for pos, ej in enumerate(candidatos):
        coincide = _tema_del_ejemplo(ej) in buscados
        comunes = len(propias & palabras(ej.get("pregunta", "")))                # 3. PALABRAS EN COMÚN
        rotacion = (pos - giro) % len(candidatos)                                # 4. ROTACIÓN reproducible
        puntuados.append(((not coincide, -comunes, rotacion), ej, coincide, comunes))
    puntuados.sort(key=lambda t: t[0])
    elegidos = puntuados[:k]

    detalle = {
        "criterio": "clasificacion: tipo + tema",
        "temas_detectados": buscados,
        "ejemplos": [{"id": ej.get("id"), "tema": _tema_del_ejemplo(ej), "coincide_tema": coincide,
                      "palabras_comunes": comunes} for _, ej, coincide, comunes in elegidos],
    }
    return [ej for _, ej, _, _ in elegidos], detalle


def seleccionar(tipo: str, pregunta: str, modo: str = config.FEWSHOT_MODE, k: int = config.FEWSHOT_K,
                operacion: str | None = None) -> list[dict]:
    return seleccionar_con_detalle(tipo, pregunta, modo, k, operacion)[0]
