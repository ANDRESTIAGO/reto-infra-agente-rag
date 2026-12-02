# Trazas: 02_error_antes

Generadas con `python scripts/trazas_demo.py docs/trazas/preguntas_error.json docs/trazas/02_error_antes`. Traza completa (JSON por línea) en `02_error_antes.jsonl`.

## 1. ¿Qué pasa si no se cumple un SLO de 99,9 %?

*Propósito:* Pregunta conceptual con porcentaje y el verbo «cumple»: caso de decisión incorrecta · `trace_id` b785d2c188ac · 2026-12-02T22:09:53+00:00 · latencia total 1640 ms

- vía **regla R2** → tipo `calculo` → acción **HERRAMIENTA** (confianza 1.0)
- herramienta `ninguna` con {} → faltan: ['qué quieres calcular: tiempo de caída permitido, disponibilidad lograda, componentes en serie o en paralelo, o disponibilidad a partir de MTTF/MTTR']
- respuesta fija (guarda), sin llamar al generador

**Respuesta:**

> Para hacer el cálculo me falta: qué quieres calcular: tiempo de caída permitido, disponibilidad lograda, componentes en serie o en paralelo, o disponibilidad a partir de MTTF/MTTR. ¿Me lo indicas?

## 2. ¿Por qué se recomienda no fijar un SLO del 100 % y cuántos problemas trae?

*Propósito:* Segunda pregunta conceptual con porcentaje y «cuántos»: mismo patrón · `trace_id` 871e4134a9ad · 2026-12-02T22:09:54+00:00 · latencia total 1568 ms

- vía **regla R2** → tipo `calculo` → acción **HERRAMIENTA** (confianza 1.0)
- herramienta `ninguna` con {} → faltan: ['qué quieres calcular: tiempo de caída permitido, disponibilidad lograda, componentes en serie o en paralelo, o disponibilidad a partir de MTTF/MTTR']
- respuesta fija (guarda), sin llamar al generador

**Respuesta:**

> Para hacer el cálculo me falta: qué quieres calcular: tiempo de caída permitido, disponibilidad lograda, componentes en serie o en paralelo, o disponibilidad a partir de MTTF/MTTR. ¿Me lo indicas?
