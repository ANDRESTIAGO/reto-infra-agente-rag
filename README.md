# Agente de Infraestructura de TI con RAG y few-shot dinámico

Agente especializado en temas de Infraestructura de TI que responde por Telegram.
En cada consulta **clasifica la pregunta** con una lógica propia y decide si:

- **consulta un corpus** de documentos técnicos verificables (RAG, con cita de documento y página),
- **ejecuta una herramienta propia** (calculadora de disponibilidad y SLA), o
- **responde directamente**.

La redacción usa **few-shot dinámico** (Ruta 2): según el tipo de pregunta se seleccionan ejemplos resueltos de un banco versionado y se incluyen en el prompt.

> **Estado:** en construcción (fase F0 — prerrequisitos y repositorio).

## Arquitectura (resumen)

| Componente | Tecnología |
|---|---|
| Lenguaje | Python 3.11 (sin LangChain; lógica de decisión escrita desde cero) |
| Canal | Telegram Bot API con long polling |
| Modelo | Claude Haiku 5.5 (API de Anthropic) |
| Embeddings | `intfloat/multilingual-e5-small` (local) |
| Base vectorial | Qdrant |
| Herramienta propia | Calculadora de disponibilidad y SLA |
| Despliegue | Docker Compose en AWS Lightsail |

El diagrama completo se añadirá en `docs/`.

## Requisitos para levantar el proyecto

- Git
- Docker y Docker Compose
- Python 3.11 (solo para desarrollo local fuera de Docker)
- Un token de bot de Telegram y una API key de Anthropic

## Puesta en marcha

> Se completará a medida que avancen las fases.

1. Clonar el repositorio.
2. Copiar `.env.example` a `.env` y completar los valores.
3. `docker compose up -d`

## Corpus e ingesta (RAG)

Fuentes públicas verificables, listadas con licencia y huella SHA-256 en [`data/SOURCES.md`](data/SOURCES.md).

```bash
python -m venv .venv && .venv/Scripts/activate        # Windows (Linux: source .venv/bin/activate)
pip install -r requirements.txt
python scripts/download_corpus.py            # descarga lo que falte (incluida la fuente no versionada)
python scripts/download_corpus.py --verify   # comprueba las huellas
python -m app.rag.ingest                     # extrae y fragmenta -> data/index/chunks.jsonl
pytest                                       # pruebas
```

- **PDF:** se cita por **página del PDF** (1 = primera hoja del archivo). Las páginas de índice se descartan.
- **HTML:** se cita por **sección** (títulos h1–h3). Los RFC en texto plano se citan por página y sección.
- **Fragmentos:** ~400 tokens con ~60 de solapamiento, contados con el tokenizador de e5-small; nunca cruzan páginas ni secciones (máximo del modelo: 512).

## Separación entre datos de entrenamiento y evaluación

> Se completará en las fases F2 y F7. Procedimiento previsto: el conjunto de evaluación se escribe y congela primero (commit + tag + hash); el banco de ejemplos se escribe después y se verifica con un script anti-fuga (coincidencia exacta, trigramas y similitud de embeddings) más revisión manual.

## Seguridad

Los secretos van en `.env`, que está excluido del control de versiones. Este repositorio solo incluye `.env.example`.
