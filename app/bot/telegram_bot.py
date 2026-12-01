"""Bot de Telegram con long polling (no necesita dominio, IP pública ni certificado).

Mientras el agente procesa, el bot reenvía la acción "escribiendo…" cada ~4 s,
porque Telegram la muestra solo unos 5 segundos.

Uso (desde la raíz del repositorio):
    python -m app.bot.telegram_bot
IMPORTANTE: solo puede haber UNA instancia haciendo long polling con el mismo token
(si hay dos, Telegram responde 409 Conflict).
"""
import asyncio
import logging
import os

from telegram import Update
from telegram.constants import ChatAction, ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from app.agent.core import responder
from app.bot.formatting import a_html_telegram, dividir

TYPING_CADA_S = 4
BIENVENIDA = ("¡Hola! Soy el asistente de <b>Infraestructura de TI</b>.\n\n"
              "• Respondo dudas del curso citando documentos verificables (NIST, SRE Book, RFC…).\n"
              "• Calculo disponibilidad y SLA: caída permitida, componentes en serie o en paralelo, MTTF/MTTR.\n\n"
              "Prueba: <i>¿Qué es un SLO?</i> o <i>¿Cuántos minutos de caída permite un SLA de 99,9 % al mes?</i>")

logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO)
# httpx registra cada URL de la API de Telegram, que INCLUYE EL TOKEN: se silencia a WARNING.
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("bot")


async def _mantener_typing(context: ContextTypes.DEFAULT_TYPE, chat_id: int) -> None:
    while True:
        await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)
        await asyncio.sleep(TYPING_CADA_S)


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(BIENVENIDA, parse_mode=ParseMode.HTML)


async def on_mensaje(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    pregunta = update.effective_message.text
    typing = asyncio.create_task(_mantener_typing(context, chat_id))     # indicador de progreso
    try:
        # El agente es síncrono (modelo de embeddings + API): corre en un hilo aparte
        respuesta = await asyncio.to_thread(responder, pregunta, chat_id)
    finally:
        typing.cancel()
    t = respuesta.traza
    log.info("traza=%s via=%s tipo=%s accion=%s total=%sms", t.trace_id, t.decision.get("via"),
             t.decision.get("tipo"), t.decision.get("accion"), t.latencia_total_ms)
    for parte in dividir(a_html_telegram(respuesta.texto)):
        await update.effective_message.reply_text(parte, parse_mode=ParseMode.HTML)


async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.error("Error procesando un mensaje: %s", context.error)
    if isinstance(update, Update) and update.effective_message:
        await update.effective_message.reply_text("Ocurrió un error inesperado. Intenta de nuevo en un momento.")


async def _precargar(app: Application) -> None:
    """Carga el modelo de embeddings al arrancar para que la primera consulta no sea lenta."""
    from app.rag import embeddings
    await asyncio.to_thread(embeddings.dimension)
    log.info("Modelo de embeddings cargado; bot listo.")


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Falta TELEGRAM_BOT_TOKEN en .env")
    app = Application.builder().token(token).post_init(_precargar).build()
    app.add_handler(CommandHandler(["start", "help"], cmd_start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_mensaje))
    app.add_error_handler(on_error)
    log.info("Iniciando long polling…")
    app.run_polling(drop_pending_updates=True, allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    from app import config  # noqa: F401  (carga .env)
    main()
