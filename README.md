# Agente de Infraestructura de TI con RAG y few-shot dinámico

Agente especializado en los temas de la asignatura Infraestructura de TI, disponible en Telegram como
**[@agente_infra_ti_bot](https://t.me/agente_infra_ti_bot)**. En cada consulta **clasifica la pregunta** con una lógica
propia y decide si:

- **consulta un corpus** de documentos técnicos verificables (RAG, con cita de documento y página o sección),
- **ejecuta una herramienta propia** (calculadora de disponibilidad y SLA), o
- **responde directamente** (saludos, preguntas sobre el bot) o **rechaza** lo que está fuera del dominio.

La redacción usa **few-shot dinámico (Ruta 2)**: según el tipo y el tema de la pregunta se eligen 3 ejemplos resueltos
de un banco propio y versionado, y se incluyen en el prompt junto con instrucciones especializadas del tipo.

## Contenido

1. [Arquitectura](#arquitectura)
2. [Modelos y su función](#modelos-y-su-función)
3. [Puesta en marcha (reproducible)](#puesta-en-marcha-reproducible)
4. [Despliegue en el VPS](#despliegue-en-el-vps)
5. [Canal: Telegram](#canal-telegram)
6. [RAG: corpus, ingesta y búsqueda](#rag-corpus-ingesta-y-búsqueda)
7. [Conjunto de evaluación y recuperación (hits@k)](#conjunto-de-evaluación-y-recuperación-hitsk)
8. [Herramienta propia: calculadora de disponibilidad y SLA](#herramienta-propia-calculadora-de-disponibilidad-y-sla)
9. [Lógica de decisión (escrita desde cero)](#lógica-de-decisión-escrita-desde-cero)
10. [Trazas de decisión](#trazas-de-decisión)
11. [Banco de ejemplos y criterio de clasificación](#banco-de-ejemplos-y-criterio-de-clasificación)
12. [Separación entre datos de entrenamiento y evaluación](#separación-entre-datos-de-entrenamiento-y-evaluación)
13. [Comparación con banco de ejemplos y sin él](#comparación-con-banco-de-ejemplos-y-sin-él)
14. [Few-shot dinámico frente a fine-tuning](#few-shot-dinámico-frente-a-fine-tuning)
15. [Evidencias](#evidencias)
16. [Seguridad](#seguridad)
17. [Estructura del repositorio](#estructura-del-repositorio)

## Arquitectura

![Diagrama de arquitectura y despliegue](docs/diagrama_arquitectura.png)

| Componente | Tecnología | Responsabilidad |
|---|---|---|
| Canal | `python-telegram-bot`, long polling | Recibe mensajes, reenvía «escribiendo…» cada 4 s y convierte el formato a HTML de Telegram |
| Ciclo del agente | `app/agent/core.py` (propio) | Decide → ejecuta → guardas → redacta → registra la traza |
| Lógica de decisión | `app/agent/decision.py` (propio) | Reglas R1 y R2, corrección 1b, clasificador de respaldo, palabras clave, RAG por defecto |
| RAG | `multilingual-e5-small` local + Qdrant 1.20.2 | Recupera k = 4 fragmentos con su cita (documento + página o sección) |
| Herramienta | `app/tools/sla.py` (propia) | Disponibilidad y SLA con `Decimal`, validación y casos límite |
| Few-shot dinámico | `app/agent/fewshot.py` + `data/bank/` | 3 ejemplos por consulta elegidos por tipo y tema |
| Trazas | `app/tracing/trace.py` | Una línea JSONL por consulta en `traces/` |
| Despliegue | Docker Compose en AWS Lightsail | Contenedores `agente` y `qdrant`, reinicio automático |

**Por qué así.** Long polling evita dominio, IP pública y certificado. El bot no publica ningún puerto y Qdrant solo
escucha en `127.0.0.1`: el servidor únicamente hace conexiones salientes (Telegram y Anthropic). Los secretos viven en
`.env` del servidor, fuera de Git y de la imagen. Los embeddings son locales: la búsqueda no cuesta dinero ni depende de
otra API. No se usa ningún framework de agentes (ni LangChain, ni LangGraph): el ciclo de decisión es código propio.

Diagramas en Mermaid de los componentes, del recorrido de una consulta y del despliegue:
[`docs/arquitectura.md`](docs/arquitectura.md).

## Modelos y su función

| Modelo | Dónde corre | Función | Justificación |
|---|---|---|---|
| Claude Haiku 5.5 (`claude-haiku-5-5`) | API de Anthropic | Clasificador de respaldo (salida JSON con esquema: tipo, confianza, operación y parámetros) y redactor de la respuesta final | Un solo modelo para ambas funciones: barato (≈ USD 0,001–0,002 por pregunta), rápido y sigue bien las instrucciones y los ejemplos. Con un solo modelo no hace falta LiteLLM |
| `intfloat/multilingual-e5-small` | Local (CPU, dentro del contenedor) | Embeddings para el RAG (384 dimensiones) | Multilingüe: preguntas en español sobre fuentes en inglés; sin costo por consulta |

Ajustes del modelo: `effort` bajo y máximo 4 096 tokens de salida (`app/llm/claude.py`).

## Puesta en marcha (reproducible)

Requisitos: Git, Docker con Docker Compose, un token de bot de Telegram (de @BotFather) y una API key de Anthropic.
Python 3.11 solo hace falta para desarrollar fuera de Docker.

1. Clonar el repositorio:
   `git clone https://github.com/ANDRESTIAGO/reto-infra-agente-rag && cd reto-infra-agente-rag`
2. Copiar `.env.example` a `.env` y completar `TELEGRAM_BOT_TOKEN` y `ANTHROPIC_API_KEY`
   (Compose sobrescribe `QDRANT_URL` y `TRACES_DIR` para la red interna).
3. Obtener la fuente no redistribuible (fuente 20, AWS; no está en Git por su licencia):
   `python3 scripts/download_corpus.py`. Después, `git diff data/sources.lock.json` debe quedar vacío; si cambia la
   huella, la página cambió desde la evaluación.
4. Construir y levantar: `docker compose up -d --build`
   (imagen `python:3.11-slim`, PyTorch solo CPU y el modelo e5 incluido).
5. Construir el índice una vez (con Qdrant encendido):
   `docker compose run --rm agente sh -c "python -m app.rag.ingest && python -m app.rag.index"`
6. Ver el registro con `docker compose logs -f agente` y escribir `/start` al bot.

Apagar conservando el índice: `docker compose stop` (no usar `down -v`, que borra el volumen del índice).
Solo puede haber una copia del bot encendida con el mismo token; si hay dos, Telegram responde `409 Conflict`.

Desarrollo local sin Docker para el agente:

```bash
python -m venv .venv && .venv/Scripts/activate        # Windows (Linux: source .venv/bin/activate)
pip install -r requirements.txt
docker compose up -d qdrant
python scripts/download_corpus.py --verify            # comprueba las huellas SHA-256
python -m app.rag.ingest && python -m app.rag.index   # fragmenta e indexa
python -m app.agent.core "¿Qué es un SLO?"            # una consulta por consola, con su traza
python -m pytest                                      # 97 pruebas
```

## Despliegue en el VPS

| | |
|---|---|
| Proveedor | AWS Lightsail, región us-east-1 (Virginia) |
| Instancia | Ubuntu 24.04 LTS · 2 vCPU · 4 GB RAM · 80 GB SSD · swap de 2 GB |
| Ejecución | Docker Compose: `agente` y `qdrant`, ambos con `restart: unless-stopped` |
| Red | Solo conexiones salientes; ningún puerto de la aplicación abierto a internet; Qdrant en `127.0.0.1` |
| Código | Clonado con una deploy key **de solo lectura** registrada solo en este repositorio |
| Datos | Índice en el volumen `qdrant_storage` (sobrevive a la reconstrucción de la imagen); trazas en `./traces` del host |
| Reinicio | Probado con `sudo reboot`: los dos contenedores vuelven solos y el bot responde sin intervención |

Operación en el servidor (consola SSH, dentro de `~/reto-infra-agente-rag`):

| Tarea | Comando |
|---|---|
| Ver estado | `docker compose ps` |
| Ver registro del bot | `docker compose logs -f --tail 50 agente` |
| Actualizar a la última versión | `git pull && docker compose up -d --build` |
| Reconstruir el índice | `docker compose run --rm agente sh -c "python -m app.rag.ingest && python -m app.rag.index"` |

Capturas del servidor en [Evidencias](#evidencias).

## Canal: Telegram

- Telegram Bot API con **long polling** (`app/bot/telegram_bot.py`), sin webhook.
- Mientras el agente trabaja, el bot reenvía la acción **`typing`** cada 4 s («escribiendo…»).
- Las respuestas se convierten de Markdown a HTML de Telegram (`app/bot/formatting.py`) y se parten si superan el
  límite de longitud de un mensaje.
- Comandos: `/start` y `/help`; cualquier otro texto se procesa como pregunta.

## RAG: corpus, ingesta y búsqueda

**Corpus:** 20 documentos públicos y verificables elegidos por los temas del curso. Tabla completa con URL, licencia y
huella SHA-256 en [`data/SOURCES.md`](data/SOURCES.md); archivos en `data/corpus/`.

| # | Documento | Tema |
|---|---|---|
| 1 | NIST SP 800-145 — The NIST Definition of Cloud Computing | Nube, elasticidad |
| 2 | NIST SP 800-34 Rev. 1 — Contingency Planning Guide | Continuidad, BIA, RTO/RPO, DR |
| 3 | NIST SP 800-207 — Zero Trust Architecture | Seguridad: Zero Trust |
| 4 | NIST SP 800-63B-4 — Digital Identity Guidelines | Seguridad: autenticación, MFA |
| 5 | RFC 8446 — TLS 1.3 | Seguridad: cifrado en tránsito |
| 6 | M. Kleppmann — Distributed Systems (Cambridge, 2021/22) | Sistemas distribuidos |
| 7–11 | Google SRE Book — cap. 3, 4, 6, 19 y 20 | Riesgo, SLO, monitoreo, balanceo de carga |
| 12 | W3C — Trace Context | Observabilidad: trazas distribuidas |
| 13 | OpenTelemetry — Observability primer | Observabilidad |
| 14–15 | FinOps Foundation — Framework y Phases | FinOps |
| 16 | M. Nygard — Documenting Architecture Decisions | ADR |
| 17–18 | C4 model — Home y Deployment diagram | Diagramas de arquitectura |
| 19 | Wikipedia — Fallacies of distributed computing | Sistemas distribuidos |
| 20 | AWS Well-Architected, Reliability — Availability | Disponibilidad serie/paralelo (no se redistribuye: se descarga con script) |

**Ingesta** (`app/rag/`):

- **PDF:** se cita por **página del PDF** (1 = primera hoja del archivo); las páginas de índice se descartan.
- **HTML:** se cita por **sección** (títulos h1–h3). Los RFC se citan por página y sección.
- **Fragmentos:** ~400 tokens con ~60 de solapamiento, contados con el tokenizador de e5-small; nunca cruzan páginas
  ni secciones. Resultado: **1 334 fragmentos**, cada uno con su etiqueta de cita.

**Búsqueda:** e5-small + Qdrant, **k = 4**. Umbral de evidencia **0,76** sobre el mejor puntaje, calibrado con
preguntas de desarrollo (`eval/dev/`, `scripts/calibrate_threshold.py`) que no forman parte de la evaluación. Si
ningún fragmento lo supera, el agente responde que no encontró evidencia en vez de usar conocimiento propio. Las
respuestas de contenido se construyen solo con los fragmentos recuperados y cada afirmación lleva
`[documento, página o sección]`.

## Conjunto de evaluación y recuperación (hits@k)

[`eval/questions.json`](eval/questions.json): **20 preguntas**, cada una con `respuesta_esperada` y `fuente`
(documento y página o sección). Se congelaron el 2026-11-30 con el tag **`eval-freeze-v1`** antes de medir; la fuente
esperada se ubicó buscando el pasaje por palabras clave, no con el buscador vectorial. Criterio y método en
[`eval/README.md`](eval/README.md).

**k declarado = 4.** Acierto: algún fragmento de los 4 primeros es del documento esperado y de la página o sección
esperada.

| Id | Pregunta | Fuente esperada | Posición del primer acierto |
|---|---|---|---|
| E01 | Elasticidad rápida en la nube según NIST | NIST SP 800-145 p. 6 | 1 |
| E02 | Nube privada vs nube comunitaria según NIST | NIST SP 800-145 p. 7 | — (fuera de los 4) |
| E03 | Por qué Google no persigue el 100 % de disponibilidad | SRE cap. 3 § Embracing Risk | 2 |
| E04 | Disponibilidad agregada a partir de solicitudes | SRE cap. 3 § Measuring Service Risk | 1 |
| E05 | Diferencia entre SLA y SLO | SRE cap. 4 § Agreements | 2 |
| E06 | Monitoreo de caja negra vs caja blanca | SRE cap. 6 § Black-Box Versus White-Box | 1 |
| E07 | Problemas del balanceo de carga basado en DNS | SRE cap. 19 § Load Balancing Using DNS | 1 |
| E08 | Estado *lame duck* de un backend | SRE cap. 20 § Lame Duck State | 1 |
| E09 | Sitio alterno frío, tibio y caliente | NIST SP 800-34r1 p. 36, 61 | 2 |
| E10 | Tiempo máximo tolerable de inactividad (MTD) | NIST SP 800-34r1 p. 31 | 1 |
| E11 | Principios de una arquitectura Zero Trust | NIST SP 800-207 p. 15, 16 | 4 |
| E12 | Longitud mínima de contraseña (SP 800-63B-4) | NIST SP 800-63B-4 p. 25 | 1 |
| E13 | Datos 0-RTT en TLS 1.3 y sus riesgos | RFC 8446 p. 17–19 | 1 |
| E14 | Funcionamiento de un reloj de Lamport | Kleppmann p. 35, 36 | 1 |
| E15 | Modelos síncrono, parcialmente síncrono y asíncrono | Kleppmann p. 19, 20 | 2 |
| E16 | Operación idempotente y reintentos | Kleppmann p. 48 | 1 |
| E17 | Falacias de la computación distribuida | Wikipedia § The fallacies / History | 3 |
| E18 | Secciones de un ADR según Nygard | Nygard § Decision | 2 |
| E19 | Qué es un *span* en el trazado distribuido | OpenTelemetry § Spans | 2 |
| E20 | Acciones de la fase Optimize de FinOps | FinOps Phases § Optimize | 2 |

| Medida | hits@1 | hits@3 | **hits@4 (k declarado)** | hits@5 |
|---|---|---|---|---|
| Preguntas con el fragmento correcto entre los k primeros | 10/20 | 18/20 | **19/20 (95 %)** | 19/20 |

E02 queda fuera: la pregunta está en español y la fuente en inglés, y «privada» se acerca a *private key* y
*private network* (TLS, Zero Trust). No se ajustó el sistema mirando ese caso para no inflar la medición. Detalle y
puntajes: [`retrieval_report.md`](eval/results/retrieval_report.md) y
[`retrieval_analysis.md`](eval/results/retrieval_analysis.md). Reproducir: `python -m eval.retrieval_eval`.

## Herramienta propia: calculadora de disponibilidad y SLA

`app/tools/sla.py` — sin dependencias externas, aritmética con `Decimal`.

| Operación | Fórmula |
|---|---|
| `downtime_permitido` | caída = (1 − A) × duración del periodo |
| `disponibilidad_lograda` | A = 1 − caída / duración (e indica si alcanza un SLA objetivo) |
| `serie` | A = A1 × A2 × … × An |
| `paralelo` | A = 1 − (1 − A1)(1 − A2)…(1 − An) |
| `desde_mttf_mttr` | A = MTTF / (MTTF + MTTR) |

Convenciones: **mes = 730 h** (año/12, como en el curso; se admite un mes de 28–31 días), año = 8 760 h.

**Validación y casos límite:** porcentaje o fracción, rangos (0–100 %), NaN, unidades y periodos desconocidos, listas
vacías, máximo 50 componentes, caída mayor que el periodo. Los errores se devuelven en español y
`sla.ejecutar(...)`, el punto de entrada del agente, nunca lanza excepciones. **41 pruebas**
(`pytest tests/test_sla.py`) con valores contrastados con las diapositivas del curso, el SRE Book y AWS.

Ejemplos del agente (trazas 5–9): 99,9 % al mes → **43 min 48 s**; dos componentes de 98 % en paralelo → **99,96 %**;
MTTF 1 000 h y MTTR 2 h → **99,8004 %**; un SLA de 101 % se rechaza; si falta el porcentaje, lo pide.

## Lógica de decisión (escrita desde cero)

`app/agent/decision.py` y `app/agent/core.py`. Seis tipos: `definicion`, `comparacion`, `procedimiento`, `calculo`,
`saludo_meta` y `fuera_dominio`.

1. **R1 — saludo corto o pregunta sobre el bot** (regla propia, sin modelo) → respuesta directa.
2. **R2 — porcentaje + verbo de cálculo, o MTTF y MTTR** (regla propia) → herramienta. Como el cálculo necesita
   parámetros, R2 también llama al clasificador para extraerlos.
3. **1b — corrección de R2:** si el clasificador dice otro tipo, con confianza ≥ 0,6 y **sin operación** de cálculo,
   R2 se descarta (p. ej. «¿Qué pasa si no se cumple un SLO de 99,9 %?» es conceptual). Ver [Trazas](#trazas-de-decisión).
4. **Clasificador de respaldo:** Claude Haiku 5.5 con salida JSON restringida a los 6 tipos + confianza + parámetros.
5. **Palabras clave** si la API falla o la confianza es < 0,6; **RAG por defecto** si aún hay duda.
6. **Tabla de política:** definición, comparación y procedimiento → RAG · cálculo → herramienta ·
   saludo/meta → directa · fuera de dominio → rechazo.
7. **Guardas deterministas** (sin modelo): sin evidencia (umbral 0,76) → respuesta fija; datos de cálculo faltantes →
   se piden; error de la calculadora → se explica. Nunca se inventan.
8. **Redacción** (`generator.py`, `prompts.py`): prompt de sistema fijo + instrucciones del tipo + 3 ejemplos del banco
   + fragmentos con su etiqueta de cita o resultado de la calculadora.
9. **Traza** (`app/tracing/trace.py`): una línea JSONL por consulta en `traces/`.

Pruebas sin API: `pytest tests/test_agent.py`.

## Trazas de decisión

[`docs/trazas/`](docs/trazas/README.md): **17 conversaciones** generadas con el mismo ciclo que usa el bot
(`app.agent.core.responder`), en `.jsonl` (completo) y `.md` (legible). Cada traza registra la decisión (regla o
clasificador, tipo, acción, confianza y salida cruda del clasificador), la recuperación (4 fragmentos con puntaje y
cita), la herramienta (entrada y salida), los ejemplos few-shot elegidos y por qué, tokens, latencia y la respuesta.

| # | Ruta | Vía de decisión | Qué muestra |
|---|---|---|---|
| 1 | DIRECTA | regla R1 | saludo corto sin llamar al clasificador |
| 2 | RAG | clasificador | definición con citas |
| 3 | RAG | clasificador | comparación (RTO vs RPO) |
| 4 | RAG | clasificador | procedimiento en pasos (handshake TLS 1.3) |
| 5 | HERRAMIENTA | regla R2 | caída permitida (43 min 48 s) |
| 6 | HERRAMIENTA | R2 + parámetros del clasificador | paralelo (99,96 %) |
| 7 | HERRAMIENTA | regla R2 | MTTF/MTTR (99,8004 %) |
| 8 | HERRAMIENTA → guarda | regla R2 | caso límite: 101 % rechazado |
| 9 | HERRAMIENTA → guarda | clasificador | dato faltante: lo pide en vez de inventarlo |
| 10 | RAG | clasificador | tema sin evidencia en el corpus (Terraform vs Ansible): lo declara |
| 11 | RECHAZO | clasificador | fuera de dominio |
| 12 | DIRECTA | regla R1 | cierre de la conversación |
| 13–14 | HERRAMIENTA | regla R2 | **decisión incorrecta** (código anterior) |
| 15–17 | RAG / HERRAMIENTA | clasificador (corrige R2) / R2 | **las mismas preguntas corregidas** + control de regresión |

**Decisión incorrecta y su corrección.** «¿Qué pasa si no se cumple un SLO de 99,9 %?» es conceptual, pero tiene un
porcentaje y el verbo «cumple»: R2 la envió a la calculadora, que respondió «me falta: qué quieres calcular». La traza
mostró que el clasificador (llamado por R2 para extraer parámetros) ya decía `tipo = "definicion"`, confianza 0,8 y
`operacion = "ninguna"`, y la regla lo ignoraba. La corrección (paso 1b, `corrige_r2`) deja que el clasificador vete
R2 solo en ese caso; la traza registra `via = "clasificador (corrige R2)"` y el motivo. Después de la corrección, las
dos preguntas van al RAG con citas del SRE Book y la pregunta de control sigue yendo a la calculadora. Pruebas:
`test_r2_se_descarta_si_el_clasificador_dice_que_es_conceptual` y
`test_r2_se_mantiene_si_el_clasificador_ve_una_operacion_o_duda`.

## Banco de ejemplos y criterio de clasificación

[`data/bank/`](data/bank/) — **120 ejemplos propios, versionados y organizados por tipo** (un archivo por tipo, 20 por
tipo): `definicion.jsonl`, `comparacion.jsonl`, `procedimiento.jsonl`, `calculo.jsonl`, `saludo_meta.jsonl` y
`fuera_dominio.jsonl`. Cada línea es un ejemplo:

```json
{"id": "def-04", "tipo": "definicion", "tema": "sre", "pregunta": "…", "respuesta": "…",
 "fuentes": ["sre-ch04|§ Service Level Objectives > Indicators|0"]}
```

- **RAG** (definición, comparación, procedimiento): la respuesta modelo se redactó a partir de **fragmentos reales del
  corpus**; `fuentes` lista sus `chunk_id` y cada cita es la etiqueta exacta que el agente genera para ese fragmento.
  Los ejemplos muestran el formato de cada tipo (definición + viñetas, «Aspecto: A / B», pasos numerados), una cita
  por afirmación y qué hacer si los fragmentos no cubren parte de la pregunta.
- **Cálculo:** la respuesta reproduce exactamente la salida de la calculadora para los parámetros del campo `calculo`.
- **Saludo / meta** y **fuera de dominio:** respuestas cortas sin citas; las de fuera de dominio sugieren una
  pregunta válida.

**Criterio de selección: por clasificación** (`app/agent/fewshot.py`, activo por defecto con
`FEWSHOT_MODE=classification`, `FEWSHOT_K=3`). No usa embeddings: es una regla explícita, distinta de la recuperación
del RAG.

1. **Tipo:** solo entran los 20 ejemplos del tipo que decidió la lógica de decisión.
2. **Tema:** una tabla de palabras clave escrita a mano (`TEMAS`) detecta los temas de la pregunta (SRE, balanceo,
   continuidad, Zero Trust, autenticación, TLS…) y se prefieren los ejemplos de esos temas. En **cálculo** el tema es
   la **operación** que eligió la decisión (`serie`, `paralelo`, `downtime_permitido`…).
3. **Palabras en común:** desempata por número de palabras de contenido compartidas con la pregunta del ejemplo.
4. **Rotación reproducible:** si sigue el empate, el orden lo fija un CRC32 de la pregunta: la misma pregunta elige
   siempre los mismos ejemplos, pero un tipo no usa siempre los mismos tres.

Los ejemplos cambian con cada pregunta; con `FEWSHOT_MODE=off` el bloque desaparece. La traza guarda en `fewshot` los
temas detectados y, por cada ejemplo, su tema, si coincidió y cuántas palabras comparte. Pruebas:
`pytest tests/test_fewshot.py tests/test_bank.py`.

## Separación entre datos de entrenamiento y evaluación

**Paso 1 — Congelamiento (2026-11-30).** El conjunto de evaluación, las 10 preguntas de comparación y los criterios de
medición se escribieron **antes** de medir y **antes** del banco de ejemplos, y se congelaron en el commit `7ba9ad3`
con el tag **`eval-freeze-v1`**. Huellas SHA-256:

```text
50975290456c21b83e55a0b925a527ae9e5b218059b1110d95622b7f8acab857  eval/questions.json
3b369db37a48014b2ecd87bc353782eae9ecbd8e53ea9b8779803119e74964d9  eval/comparison_questions.json
71ca363d72b0d563f83dc703b04be528986a57c07be7364654b528ddae52809f  eval/README.md
```

Verificación: `python scripts/freeze_hashes.py --check` (calcula las huellas desde git, no desde la copia local).

**Paso 2 — Banco de ejemplos (2026-12-02).** Se escribió después del congelamiento y se verificó con
`python scripts/check_bank.py`, que comprueba formato, que cada cita exista en el corpus, que los cálculos coincidan
con la calculadora y la **fuga** contra las 30 preguntas congeladas con cuatro pruebas: coincidencia exacta
normalizada, trigramas de palabras, similitud de embeddings e5 y **mismos números**. Por defecto solo muestra ids y
puntajes, sin el texto de la evaluación.

- La primera pasada marcó 15 ejemplos; otros 3 cercanos al umbral se cambiaron por precaución. Se cambiaron **de tema
  o de datos**, no solo de redacción, para no dejar paráfrasis.
- La revisión manual (`check_bank.py --mostrar`) encontró un cálculo en serie con los mismos tres porcentajes que una
  pregunta de comparación, que los embeddings no marcaban; de ahí la regla «mismos números». En total se reemplazaron
  21 ejemplos.
- Resultado final: 0 coincidencias exactas, 0 pares con los mismos números, trigramas máx. 0,167 (umbral 0,30),
  coseno máx. 0,9185 (umbral 0,92); los pares más parecidos son cálculos con otros números.

**Paso 3 — Comparación (2026-12-02).** Se midió con el banco ya cerrado; desde entonces el banco no se modifica.

**Declaración de autoría.** Los ejemplos del banco y el borrador del conjunto de evaluación los redactó un asistente
de IA (Claude) por indicación del estudiante, que los revisó y aprobó. Por eso la separación no se apoya en la memoria
de quien redacta, sino en la verificación objetiva anterior. Las preguntas de `eval/dev/` solo se usaron para calibrar
el umbral y no forman parte de la evaluación.

> El `eval/README.md` congelado menciona un script `check_leakage.py`; al implementarse recibió el nombre
> `scripts/check_bank.py`. No se renombró en el archivo congelado para no alterar su huella.

## Comparación con banco de ejemplos y sin él

**Criterio declarado por escrito antes de medir** en [`eval/README.md`](eval/README.md) (tag `eval-freeze-v1`) y
llevado a la práctica en [`PROTOCOLO.md`](eval/results/comparacion/PROTOCOLO.md), escrito antes de generar respuestas.
Mide **formato, estructura, uso correcto de la herramienta y citación de fuentes**, no conocimiento factual (esa función
la cumple el corpus del RAG). Cada respuesta recibe 1 o 0 por criterio:

| Criterio | Verifica | Aplica a | Medición |
|---|---|---|---|
| C1 Estructura | Sigue la plantilla de su tipo | Todas | Manual, a ciegas |
| C2 Citación | Cada afirmación de contenido cita `[documento, ubicación]` y la cita existe entre los fragmentos entregados | RAG | Script |
| C3 Herramienta | Los números coinciden con la salida de la calculadora y no inventa parámetros | Cálculo | Script |
| C4 Fidelidad | No afirma nada fuera del contexto; si no hay evidencia, lo declara | RAG y sin evidencia | Manual, a ciegas |
| C5 Idioma y extensión | Español y ≤ 250 palabras | Todas | Script |

**Condiciones:** las dos versiones reciben las mismas 10 preguntas, el mismo prompt de sistema y los mismos fragmentos
recuperados. La decisión, los 4 fragmentos y el resultado de la calculadora se **congelaron una vez**
(`contexto.json`) y se entregaron iguales a A y B. Mismo modelo y ajustes, una respuesta por versión. **Solo varía el
bloque de ejemplos:** A = sin banco (`FEWSHOT_MODE=off`) · B = 3 ejemplos por clasificación (tipo + tema).

**Calificación:** C2, C3 y C5 por script (`tests/test_compare.py` prueba esas reglas). C1 y C4 a ciegas: las dos
respuestas de cada pregunta aparecen como X e Y en orden aleatorio y la clave está en un archivo aparte. C1 y C4 los
calificó el asistente de IA por delegación del estudiante, sin abrir la clave hasta terminar; los motivos de cada 0
están en [`calificacion_manual_notas.md`](eval/results/comparacion/calificacion_manual_notas.md).

**Resultados de las 10 preguntas** (1 = sí · 0 = no · — = no aplica):

| Pregunta | Ruta | C1 A | C1 B | C2 A | C2 B | C3 A | C3 B | C4 A | C4 B | C5 A | C5 B |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C01 | RAG | 1 | 1 | 1 | 1 | — | — | 1 | 1 | 1 | 1 |
| C02 | RAG | 1 | 1 | 1 | 1 | — | — | 1 | 1 | 1 | 1 |
| C03 | RAG | 0 | 1 | 1 | 1 | — | — | 0 | 1 | 1 | 1 |
| C04 | RAG | 1 | 1 | 1 | 1 | — | — | 1 | 1 | 1 | 1 |
| C05 | RAG | 1 | 1 | 1 | 1 | — | — | 0 | 1 | 1 | 1 |
| C06 | HERRAMIENTA | 1 | 1 | — | — | 1 | 1 | — | — | 1 | 1 |
| C07 | HERRAMIENTA | 1 | 1 | — | — | 1 | 1 | — | — | 1 | 1 |
| C08 | HERRAMIENTA | 1 | 1 | — | — | — | — | — | — | 1 | 1 |
| C09 | DIRECTA | 1 | 1 | — | — | — | — | — | — | 1 | 1 |
| C10 | RECHAZO | 1 | 1 | — | — | — | — | — | — | 1 | 1 |

| Versión | Criterios con 1 | Puntaje | Tokens de entrada (prom.) | Tokens de salida (prom.) | Latencia del generador (prom.) |
|---|---|---|---|---|---|
| A — sin banco | 29/32 | 91 % | 1 625 | 537 | 2,63 s |
| B — banco por clasificación | **32/32** | **100 %** | 2 498 | 581 | 2,76 s |

- **Dónde difieren:** C03 (comparación SLA vs SLO: A no siguió la plantilla «Aspecto: A … / B …» y añadió una
  afirmación que no está en los fragmentos) y C05 (sin evidencia: A ofreció «subir material», algo que el bot no
  puede recibir).
- **Costo del few-shot:** +873 tokens de entrada por respuesta (+54 %) y +0,12 s de latencia media.
- **Alcance:** 10 preguntas y una respuesta por versión; una diferencia de 3 criterios es una observación, no una
  prueba estadística.

Archivos: [`RESULTADOS.md`](eval/results/comparacion/RESULTADOS.md) (tabla generada), `respuestas.json` (respuestas),
`automatico.json` (C2, C3, C5 con motivos), `hoja_a_ciegas.md` y `calificacion_manual.csv` (C1, C4),
`clave_NO_ABRIR.json` (orden X/Y). Reproducir:

```bash
python -m eval.compare_fewshot congelar   # una vez (Qdrant + API); no sobrescribe
python -m eval.compare_fewshot generar
python -m eval.compare_fewshot calificar  # C2, C3, C5 + hoja a ciegas
python -m eval.compare_fewshot tabla      # tras llenar calificacion_manual.csv
```

## Few-shot dinámico frente a fine-tuning

| | Few-shot dinámico (este proyecto) | Fine-tuning con LoRA/QLoRA |
|---|---|---|
| ¿Cambian los pesos? | No: cambia la **entrada** de cada petición (ejemplos elegidos por clasificación) | Sí: el comportamiento queda en el adaptador o en los pesos fusionados |
| Costo por petición | Más tokens de contexto: aquí **+873 tokens (+54 %)** y +0,12 s por respuesta | No envía ejemplos en cada petición |
| Cambio de modelo | El banco se **reutiliza** con otro modelo sin reentrenar | Atado al modelo base: cambiar de modelo exige reentrenar |
| Actualizar el comportamiento | Editar `data/bank/*.jsonl` y volver a pasar `check_bank.py` | Volver a entrenar y desplegar |
| Qué aporta | **Forma** de la respuesta (estructura, citas, uso de la herramienta), no conocimiento: el contenido lo da el RAG | Igual: forma, no conocimiento confiable |

## Evidencias

Capturas del 2026-12-02 contra el bot desplegado en el VPS (en las de AWS se taparon los datos de la cuenta y las IP).
Índice detallado en [`docs/evidencia.md`](docs/evidencia.md).

| Uso del RAG | Uso de la herramienta |
|---|---|
| <img src="docs/evidencia/telegram_rag.png" width="380" alt="Respuesta RAG con citas a NIST SP 800-207"> | <img src="docs/evidencia/telegram_calculo.png" width="380" alt="Cálculo: 99,9 % al mes = 43 min 48 s"> |
| Definición de confianza cero con 6 citas a NIST SP 800-207 | 99,9 % al mes → 43 min 48 s, con fórmula y mes = 730 h |

| Telegram: indicador «typing» | Rechazo y decisión corregida |
|---|---|
| <img src="docs/evidencia/telegram_typing.png" width="380" alt="Indicador typing de Telegram"> | <img src="docs/evidencia/telegram_rechazo_y_correccion_r2.png" width="380" alt="Rechazo fuera de dominio y pregunta del SLO respondida con RAG"> |
| «••• typing» mientras el agente procesa | Pregunta fuera de dominio rechazada; la pregunta del SLO va al RAG con citas |

| VPS: contenedores en ejecución | VPS: instancia en AWS Lightsail |
|---|---|
| <img src="docs/evidencia/vps_compose_ps.png" width="380" alt="docker compose ps en el VPS"> | <img src="docs/evidencia/lightsail_instancia.png" width="380" alt="Instancia de Lightsail"> |
| `agente` y `qdrant` en *Up*, Qdrant solo en `127.0.0.1` | Ubuntu, 2 vCPU, 4 GB, 80 GB SSD, us-east-1, *Running* |

## Seguridad

- Los secretos (token de Telegram y API key de Anthropic) van en `.env`, excluido del control de versiones; el
  repositorio solo incluye [`.env.example`](.env.example).
- El `.env` del servidor no entra en la imagen (`.dockerignore`) y se pasa al contenedor con `env_file`.
- Ningún puerto de la aplicación está expuesto a internet; Qdrant solo escucha en `127.0.0.1`.
- El servidor clona el código con una deploy key de solo lectura.

## Estructura del repositorio

```text
app/
  agent/      core.py (ciclo), decision.py (lógica), fewshot.py (selector), generator.py, prompts.py
  bot/        telegram_bot.py (long polling, typing), formatting.py (Markdown → HTML de Telegram)
  llm/        claude.py (cliente de la API)
  rag/        extract, chunking, tokenizer, ingest, embeddings, store, index, retriever
  tools/      sla.py (calculadora propia)
  tracing/    trace.py (trazas JSONL)
data/
  bank/       banco de 120 ejemplos (un archivo por tipo)
  corpus/     documentos del corpus (la fuente 20 se descarga con script)
  SOURCES.md  lista de fuentes con licencia y huella SHA-256
docs/         arquitectura.md, diagrama_arquitectura.png, evidencia.md, evidencia/ (capturas), trazas/
eval/         questions.json (20), comparison_questions.json (10), README.md (criterios congelados),
              retrieval_eval.py, compare_fewshot.py, dev/ (calibración), results/
scripts/      download_corpus.py, calibrate_threshold.py, freeze_hashes.py, check_bank.py, trazas_demo.py
tests/        97 pruebas (pytest)
Dockerfile, docker-compose.yml, requirements.txt, .env.example
```
