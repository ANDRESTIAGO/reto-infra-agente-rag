# Imagen del agente (bot de Telegram + RAG + herramienta SLA).
# Construcción:  docker compose build agente
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HF_HOME=/opt/hf

WORKDIR /app

# 1) PyTorch solo CPU (el VPS no tiene GPU; evita ~2 GB de librerías CUDA).
RUN pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu

# 2) Resto de dependencias fijadas (torch ya queda satisfecho por el paso anterior).
COPY requirements.txt .
RUN pip install -r requirements.txt

# 3) Modelo de embeddings dentro de la imagen: el contenedor arranca sin descargar nada.
ARG EMBEDDING_MODEL=intfloat/multilingual-e5-small
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('${EMBEDDING_MODEL}')"

# 4) Código y corpus (los secretos NO se copian: ver .dockerignore; llegan por env_file).
COPY app ./app
COPY scripts ./scripts
COPY data ./data

# 5) Usuario sin privilegios (uid 1000 = usuario habitual del VPS, para la carpeta de trazas).
RUN useradd --uid 1000 --create-home agente \
    && mkdir -p /app/traces /app/data/index \
    && chown -R agente:agente /app/traces /app/data/index
USER agente

# Sin red de Hugging Face en ejecución: el modelo ya está en /opt/hf.
ENV HF_HUB_OFFLINE=1 \
    TRACES_DIR=/app/traces

# Long polling: no expone puertos.
CMD ["python", "-m", "app.bot.telegram_bot"]
