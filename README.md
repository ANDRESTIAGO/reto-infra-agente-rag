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

1. Clonar el repositorio.
2. Copiar `.env.example` a `.env` y completar `TELEGRAM_BOT_TOKEN` y `ANTHROPIC_API_KEY`
   (Compose sobrescribe `QDRANT_URL` y `TRACES_DIR` para la red interna).
3. Obtener la fuente no redistribuible (`data/corpus/restricted/`, no está en Git):
   copiar el archivo exacto desde el equipo donde se descargó (p. ej. con `scp`), o descargarlo con
   `python3 scripts/download_corpus.py`. En el segundo caso, `git diff data/sources.lock.json` debe
   quedar vacío; si cambia la huella, la página cambió desde la evaluación y hay que declararlo.
4. Construir y levantar: `docker compose up -d --build`
   (imagen `python:3.11-slim`, PyTorch solo CPU y el modelo e5 incluido; el bot no publica puertos).
5. Construir el índice una vez (Qdrant encendido):
   `docker compose run --rm agente sh -c "python -m app.rag.ingest && python -m app.rag.index"`
6. Ver el registro: `docker compose logs -f agente` y escribir `/start` al bot.

Para encender y apagar todo en el equipo local (y no consumir recursos ni dinero),
ver [OPERACION.md](OPERACION.md).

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

## Herramienta propia: calculadora de disponibilidad y SLA

`app/tools/sla.py` — sin dependencias externas, aritmética con `Decimal`.

| Operación | Fórmula |
|---|---|
| `downtime_permitido` | caída = (1 − A) × duración del periodo |
| `disponibilidad_lograda` | A = 1 − caída / duración (y si cumple un SLA objetivo) |
| `serie` | A = A1 × A2 × … × An |
| `paralelo` | A = 1 − (1 − A1)(1 − A2)…(1 − An) |
| `desde_mttf_mttr` | A = MTTF / (MTTF + MTTR) |

Convenciones: **mes = 730 h** (año/12, como en el curso; se admite un mes de 28–31 días), año = 8 760 h.
Valida entradas (porcentaje o fracción, rangos, NaN, unidades, periodos, listas vacías, máximo 50 componentes,
caída mayor que el periodo) y devuelve errores en español. `sla.ejecutar(...)` es el punto de entrada del agente y nunca
lanza excepciones. Pruebas: `pytest tests/test_sla.py` (valores verificados contra las diapositivas, el SRE Book y AWS).

## Lógica de decisión (escrita desde cero)

`app/agent/` — no usa agentes prefabricados (ni LangChain ni LangGraph).

1. **Reglas propias** (`decision.py`): R1 saludo corto o pregunta sobre el bot → respuesta directa;
   R2 porcentaje + verbo de cálculo (o MTTF/MTTR) → herramienta.
2. **Clasificador de respaldo**: Claude Haiku 5.5 con salida JSON restringida a 6 tipos + confianza + parámetros.
3. **Respaldo por palabras clave** si la API falla o la confianza es < 0,6; **RAG por defecto** ante la duda.
4. **Tabla de política**: definición/comparación/procedimiento → RAG · cálculo → herramienta ·
   saludo → directa · fuera de dominio → rechazo.
5. **Guardas**: sin evidencia (umbral 0,76) → respuesta fija; datos de cálculo faltantes → se piden; nunca se inventan.
6. **Redacción** (`generator.py`, `prompts.py`): instrucciones del tipo + ejemplos del banco (few-shot, F7–F8) +
   fragmentos con su etiqueta de cita o resultado de la calculadora.
7. **Trazas** (`app/tracing/trace.py`): una línea JSONL por consulta en `traces/` (ignorado por Git).

Prueba local: `python -m app.agent.core "¿Qué es un SLO?"` · pruebas sin API: `pytest tests/test_agent.py`.

## Separación entre datos de entrenamiento y evaluación

**Paso 1 — Congelamiento (hecho el 2026-11-30).** El conjunto de evaluación, las 10 preguntas de comparación y los
criterios de medición se escribieron **antes** de medir y **antes** del banco de ejemplos, y se congelaron en el
commit `7ba9ad3` con el tag **`eval-freeze-v1`**. Huellas SHA-256 del contenido congelado:

```text
50975290456c21b83e55a0b925a527ae9e5b218059b1110d95622b7f8acab857  eval/questions.json
3b369db37a48014b2ecd87bc353782eae9ecbd8e53ea9b8779803119e74964d9  eval/comparison_questions.json
71ca363d72b0d563f83dc703b04be528986a57c07be7364654b528ddae52809f  eval/README.md
```

Verificación: `python scripts/freeze_hashes.py --check` (calcula las huellas desde git, no desde la copia local).

**Paso 2 — Banco de ejemplos (fase F7, pendiente).** Se escribirá después, sin pasar las preguntas de evaluación a
ningún LLM, y se verificará con un script anti-fuga (coincidencia exacta normalizada, trigramas y similitud de
embeddings) más revisión manual de los casos más parecidos.

Las preguntas de `eval/dev/` solo se usaron para calibrar el umbral de relevancia y no forman parte de la evaluación.

## Seguridad

Los secretos van en `.env`, que está excluido del control de versiones. Este repositorio solo incluye `.env.example`.
