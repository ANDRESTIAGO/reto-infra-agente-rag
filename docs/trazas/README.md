# Trazas de decisión del agente

Entregable: **trazas de al menos 10 conversaciones que muestren la decisión del agente, incluida una con una decisión
incorrecta y su corrección.** Aquí hay **17 conversaciones** (12 + 2 + 3), generadas el 2026-12-02 con el ciclo real
del agente (`app.agent.core.responder`: reglas, clasificador Claude Haiku 5.5, Qdrant, calculadora, few-shot tipo +
tema y generador). El bot de Telegram llama a la misma función, así que la traza es idéntica a la de producción.

| Archivo | Qué contiene |
|---|---|
| [`01_recorrido.md`](01_recorrido.md) / `.jsonl` | 12 conversaciones que recorren todas las rutas |
| [`02_error_antes.md`](02_error_antes.md) / `.jsonl` | 2 conversaciones con la **decisión incorrecta** (código anterior) |
| [`03_error_despues.md`](03_error_despues.md) / `.jsonl` | las mismas 2 preguntas **ya corregidas** + 1 control de regresión |
| `preguntas_*.json` | las preguntas de entrada de cada archivo |

Regenerar (Qdrant encendido y `ANTHROPIC_API_KEY` en `.env`):

```bash
python scripts/trazas_demo.py docs/trazas/preguntas_demo.json docs/trazas/01_recorrido
```

Cada línea `.jsonl` es una traza completa: `decision` (regla o clasificador, tipo, acción, confianza y la salida
cruda del clasificador), `recuperacion` (k = 4, umbral, los 4 fragmentos con puntaje y cita), `herramienta`
(operación, entrada, faltantes, salida), `fewshot` (criterio, temas detectados y por qué se eligió cada ejemplo),
`generador` (modelo, tokens, latencia) y `respuesta`. El `.md` es el mismo contenido en forma legible.

## Recorrido (01_recorrido)

| # | Ruta | Vía de decisión | Qué muestra |
|---|---|---|---|
| 1 | DIRECTA | regla R1 | saludo corto sin llamar al clasificador |
| 2 | RAG | clasificador | definición con citas |
| 3 | RAG | clasificador | comparación (RTO vs RPO) |
| 4 | RAG | clasificador | procedimiento en pasos (handshake TLS 1.3) |
| 5 | HERRAMIENTA | regla R2 | tiempo de caída permitido (43 min 48 s) |
| 6 | HERRAMIENTA | regla R2 + parámetros del clasificador | paralelo (99,96 %) |
| 7 | HERRAMIENTA | regla R2 | MTTF/MTTR (99,8004 %) |
| 8 | HERRAMIENTA → guarda | regla R2 | **caso límite**: 101 % rechazado por la calculadora |
| 9 | HERRAMIENTA → guarda | clasificador | **dato faltante**: pide el porcentaje en vez de inventarlo |
| 10 | RAG | clasificador | **sin evidencia** (Terraform vs Ansible): lo declara |
| 11 | RECHAZO | clasificador | fuera de dominio |
| 12 | DIRECTA | regla R1 | cierre de la conversación |

## Decisión incorrecta y su corrección

**Qué pasó (02_error_antes).** «¿Qué pasa si no se cumple un SLO de 99,9 %?» es una pregunta **conceptual** (qué
consecuencias tiene incumplir un SLO), pero tiene un porcentaje y el verbo «cumple». La regla **R2** (porcentaje +
verbo de cálculo) la envió a la **calculadora**, que no encontró operación y respondió *«Para hacer el cálculo me
falta: qué quieres calcular…»*. Lo mismo con «¿Por qué se recomienda no fijar un SLO del 100 % y cuántos problemas
trae?» (porcentaje + «cuántos»).

**Diagnóstico.** La traza lo muestra: `decision.via = "regla R2"`, pero `decision.clasificador` (que se llama igual,
para extraer los parámetros del cálculo) decía `tipo = "definicion"`, confianza 0,8 y 0,85, `operacion = "ninguna"`.
El sistema tenía la información correcta y la ignoraba: la regla mandaba siempre sobre el clasificador.

**Corrección (paso 1b de `app/agent/decision.py`, función `corrige_r2`).** R2 **propone** «cálculo» y el clasificador
puede **vetarlo** solo si se cumplen las tres condiciones: dice otro tipo, con confianza ≥ 0,6 (el umbral del
clasificador), y **sin operación** de cálculo. Si el clasificador ve una operación, o duda, gana R2. La traza registra
`via = "clasificador (corrige R2)"` y el motivo en `decision.r2_descartada`.

**Resultado (03_error_despues).** Las dos preguntas van al RAG y responden con citas del SRE Book (presupuesto de
error, por qué no buscar el 100 %). El control de regresión («¿Cuántos minutos de caída permite un SLA de 99,9 % al
mes?») sigue yendo a la calculadora por R2 con el mismo resultado (43 min 48 s).

**Pruebas.** `tests/test_agent.py::test_r2_se_descarta_si_el_clasificador_dice_que_es_conceptual` y
`::test_r2_se_mantiene_si_el_clasificador_ve_una_operacion_o_duda`.

**Efecto en la comparación.** Ninguno: la comparación con y sin banco se midió antes, con el contexto congelado, y
en sus dos preguntas resueltas por R2 (C06, C07) el clasificador detectó una operación, así que la corrección no
habría cambiado esas decisiones.
