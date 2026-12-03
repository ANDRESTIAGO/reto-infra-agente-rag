# Arquitectura del agente

Tres vistas: **componentes** (qué hay y cómo se conecta), **recorrido de una consulta** (la lógica de decisión) y
**despliegue** (dónde corre). Los diagramas están en Mermaid, que GitHub dibuja directamente. Versión en imagen
(para imprimir o si el visor no dibuja Mermaid): [`diagrama_arquitectura.png`](diagrama_arquitectura.png).

![Diagrama de arquitectura y despliegue](diagrama_arquitectura.png)

## 1. Componentes

```mermaid
flowchart LR
    U([Usuario en Telegram]) <-->|Bot API<br/>long polling| BOT

    subgraph VPS["VPS AWS Lightsail · Docker Compose"]
        direction LR
        subgraph AG["Contenedor «agente» (Python 3.11)"]
            BOT["app/bot<br/>telegram_bot.py<br/>«escribiendo…» cada 4 s"]
            CORE["app/agent/core.py<br/>ciclo del agente"]
            DEC["app/agent/decision.py<br/>reglas R1, R2 (+1b)<br/>tabla de política"]
            FS["app/agent/fewshot.py<br/>selector tipo + tema"]
            GEN["app/agent/generator.py<br/>prompts.py"]
            RAG["app/rag<br/>retriever · embeddings e5-small"]
            SLA["app/tools/sla.py<br/>calculadora propia"]
            TR["app/tracing<br/>trazas JSONL"]
            BANK[("data/bank<br/>120 ejemplos")]
            BOT --> CORE
            CORE --> DEC
            CORE --> RAG
            CORE --> SLA
            CORE --> FS --> BANK
            CORE --> GEN
            CORE --> TR
        end
        QD[("Contenedor «qdrant»<br/>1 334 fragmentos<br/>volumen qdrant_storage")]
        TRF[("./traces<br/>en el host")]
        RAG -->|red interna<br/>qdrant:6333| QD
        TR --> TRF
    end

    DEC -->|clasificador de respaldo<br/>JSON con esquema| API[["API de Anthropic<br/>Claude Haiku 5.5"]]
    GEN -->|redacción| API
```

| Componente | Tecnología | Responsabilidad |
|---|---|---|
| Canal | `python-telegram-bot`, long polling | Recibe mensajes, reenvía «escribiendo…», convierte el formato a HTML de Telegram |
| Ciclo del agente | `app/agent/core.py` (propio) | Decide → ejecuta → guardas → redacta → registra |
| Lógica de decisión | `app/agent/decision.py` (propio) | Reglas R1/R2, corrección 1b, clasificador de respaldo, palabras clave, RAG por defecto |
| RAG | e5-small local + Qdrant | Recupera k = 4 fragmentos con su cita (documento + página o sección) |
| Herramienta | `app/tools/sla.py` (propia) | Disponibilidad y SLA con `Decimal`, validación y casos límite |
| Few-shot dinámico | `app/agent/fewshot.py` + `data/bank/` | 3 ejemplos por consulta: tipo + tema |
| Modelo | Claude Haiku 5.5 (API) | Clasifica (respaldo) y redacta; un único modelo, sin LiteLLM |
| Trazas | `app/tracing/trace.py` | Una línea JSONL por consulta en `traces/` |

**Por qué así.** Long polling evita dominio, IP pública y certificado. Qdrant no publica su puerto a internet
(solo `127.0.0.1`), y el bot no publica ninguno. Los secretos viven en `.env` del servidor, fuera de Git y de la
imagen. Los embeddings son locales: la búsqueda no cuesta dinero ni depende de otra API.

## 2. Recorrido de una consulta

```mermaid
flowchart TD
    Q[/Pregunta/] --> R1{R1: saludo corto o<br/>pregunta sobre el bot?}
    R1 -->|sí| DIR[DIRECTA]
    R1 -->|no| R2{R2: porcentaje + verbo de cálculo,<br/>o MTTF y MTTR?}
    R2 -->|sí| CL1[Clasificador: extrae parámetros]
    CL1 --> V{1b: el clasificador dice otro tipo,<br/>confianza ≥ 0,6 y sin operación?}
    V -->|no| HER[HERRAMIENTA]
    V -->|sí: R2 descartada| POL
    R2 -->|no| CL2[Clasificador Haiku<br/>6 tipos + confianza]
    CL2 -->|confianza ≥ 0,6| POL{Tabla de política}
    CL2 -->|falla o duda| KW[Palabras clave] -->|sin tipo| DEF[RAG por defecto]
    KW --> POL
    POL -->|definición, comparación,<br/>procedimiento| RAGN[RAG]
    POL -->|cálculo| HER
    POL -->|saludo / meta| DIR
    POL -->|fuera de dominio| REC[RECHAZO]
    DEF --> RAGN

    RAGN --> EV{mejor puntaje ≥ 0,76?}
    EV -->|no| FIJO1[Respuesta fija:<br/>sin evidencia]
    EV -->|sí| FS
    HER --> FAL{faltan datos?}
    FAL -->|sí| FIJO2[Respuesta fija:<br/>pide el dato]
    FAL -->|no| CALC[sla.ejecutar] --> OK{válido?}
    OK -->|no| FIJO3[Respuesta fija:<br/>error de la calculadora]
    OK -->|sí| FS
    DIR --> FS
    REC --> FS
    FS[Few-shot: 3 ejemplos<br/>del mismo tipo y tema] --> G[Haiku redacta: sistema fijo +<br/>instrucciones del tipo + ejemplos +<br/>fragmentos o resultado]
    G --> T[(Traza JSONL)]
    FIJO1 --> T
    FIJO2 --> T
    FIJO3 --> T
    T --> A[/Respuesta al usuario/]
```

Las respuestas fijas (guardas) no pasan por el modelo: son deterministas y no pueden inventar. Detalle de cada paso
en el [README](../README.md#lógica-de-decisión-escrita-desde-cero) y trazas reales en [`docs/trazas/`](trazas/README.md).

## 3. Despliegue

```mermaid
flowchart LR
    subgraph DEV["Equipo del estudiante (Windows 11)"]
        CODE[Código + pruebas] -->|git push| GH
    end
    GH[("GitHub<br/>repositorio público")] -->|git pull con<br/>deploy key de solo lectura| VPS
    subgraph VPS["AWS Lightsail · us-east-1 · Ubuntu 24.04 · 2 vCPU / 4 GB · swap 2 GB"]
        DC[docker compose up -d --build] --> C1[agente<br/>restart: unless-stopped]
        DC --> C2[qdrant 1.20.2<br/>127.0.0.1:6333]
        ENV[.env solo en el servidor] -.-> C1
    end
    C1 <-->|HTTPS saliente| TG[[Telegram Bot API]]
    C1 -->|HTTPS saliente| AN[[API de Anthropic]]
```

- El VPS solo necesita **conexiones salientes**: no hay puertos de la aplicación abiertos a internet.
- `restart: unless-stopped`: los contenedores vuelven solos tras un reinicio del servidor (probado el 2026-12-01).
- Actualizar: `git pull && docker compose up -d --build` (ver [Despliegue en el VPS](../README.md#despliegue-en-el-vps)).
- El índice vive en el volumen `qdrant_storage` y sobrevive a la reconstrucción de la imagen.
