"""Adapta el texto del modelo al HTML limitado que admite Telegram."""
import html
import re

TELEGRAM_MAX = 4096          # límite de caracteres por mensaje de Telegram
_NEGRITA = re.compile(r"\*\*(.+?)\*\*", re.S)
_ENCABEZADO = re.compile(r"^#{1,6}\s*(.+)$", re.M)


def a_html_telegram(texto: str) -> str:
    """Escapa HTML y convierte **negrita** y '# Título' de Markdown a <b>…</b>."""
    seguro = html.escape(texto, quote=False)
    seguro = _NEGRITA.sub(r"<b>\1</b>", seguro)
    return _ENCABEZADO.sub(r"<b>\1</b>", seguro)


def dividir(texto: str, limite: int = TELEGRAM_MAX) -> list[str]:
    """Parte un texto largo en mensajes de como máximo `limite` caracteres, cortando en saltos de línea."""
    partes, actual = [], ""
    for linea in texto.split("\n"):
        while len(linea) > limite:                      # línea gigante: corte duro
            if actual:
                partes.append(actual)
                actual = ""
            partes.append(linea[:limite])
            linea = linea[limite:]
        candidato = f"{actual}\n{linea}" if actual else linea
        if len(candidato) > limite:
            partes.append(actual)
            actual = linea
        else:
            actual = candidato
    if actual:
        partes.append(actual)
    return partes
