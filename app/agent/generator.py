"""Generador: arma el mensaje para el modelo (instrucciones + ejemplos + contexto + pregunta)."""
import json

from app.agent.prompts import INSTRUCCIONES_POR_TIPO, SISTEMA


def etiqueta_cita(hit) -> str:
    """Etiqueta corta para citar: '[NIST SP 800-145, p. 6]' o '[Google SRE Book cap. 4, § Agreements]'."""
    partes = hit.citation.split(" — ")
    fuente = partes[0]
    if fuente == "Google SRE Book" and len(partes) > 2:
        fuente += " " + partes[1].split(":")[0].replace("Cap.", "cap.")
    ubicacion = partes[-1]
    if ubicacion.startswith("§ ") and " > " in ubicacion:
        ubicacion = "§ " + ubicacion.split(" > ")[-1]      # la subsección más específica
    return f"[{fuente}, {ubicacion}]"


def bloque_fragmentos(hits) -> str:
    lineas = []
    for i, h in enumerate(hits, start=1):
        lineas.append(f"Fragmento {i} — cita con: {etiqueta_cita(h)}\n{h.text}")
    return "\n\n".join(lineas)


def bloque_ejemplos(ejemplos: list[dict]) -> str:
    """Ejemplos resueltos del banco (few-shot dinámico). Vacío = versión sin banco."""
    if not ejemplos:
        return ""
    partes = [f"Ejemplo {i}\nPregunta: {e['pregunta']}\nRespuesta modelo:\n{e['respuesta']}"
              for i, e in enumerate(ejemplos, start=1)]
    return "EJEMPLOS RESUELTOS (imita su formato y estilo, no su contenido):\n\n" + "\n\n".join(partes)


def construir_mensaje(pregunta: str, tipo: str, hits=None, resultado_calculo: dict | None = None,
                      ejemplos: list[dict] | None = None) -> str:
    secciones = [INSTRUCCIONES_POR_TIPO[tipo]]
    ejemplos_txt = bloque_ejemplos(ejemplos or [])
    if ejemplos_txt:
        secciones.append(ejemplos_txt)
    if hits:
        secciones.append("FRAGMENTOS:\n\n" + bloque_fragmentos(hits))
    if resultado_calculo:
        secciones.append("RESULTADO DE LA CALCULADORA:\n" + json.dumps(resultado_calculo, ensure_ascii=False, indent=2))
    secciones.append(f"PREGUNTA DEL USUARIO:\n{pregunta}")
    return "\n\n---\n\n".join(secciones)


def generar(llm, pregunta: str, tipo: str, **kwargs):
    return llm.complete(SISTEMA, construir_mensaje(pregunta, tipo, **kwargs))
