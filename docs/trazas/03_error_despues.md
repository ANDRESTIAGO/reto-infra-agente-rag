# Trazas: 03_error_despues

Generadas con `python scripts/trazas_demo.py docs/trazas/preguntas_error_despues.json docs/trazas/03_error_despues`. Traza completa (JSON por línea) en `03_error_despues.jsonl`.

## 1. ¿Qué pasa si no se cumple un SLO de 99,9 %?

*Propósito:* Misma pregunta del error, con la corrección 1b: debe ir al RAG · `trace_id` a73d9f263b99 · 2026-12-02T22:10:52+00:00 · latencia total 14812 ms

- vía **clasificador (corrige R2)** → tipo `definicion` → acción **RAG** (confianza 0.8)
- RAG k=4, mejor puntaje 0.8339 ([Google SRE Book cap. 3, § Forming Your Error Budget]), evidencia=True (umbral 0.76)
- few-shot clasificacion: tipo + tema: temas ['sre'], ejemplos ['def-04', 'def-05', 'def-19']
- generador claude-haiku-5-5: 3790/1421 tokens, 7422 ms

**Respuesta:**

> Un SLO no cumplido consume el error budget del periodo. El presupuesto de error es la parte del objetivo que puede fallar, y se mide frente al SLO fijado [Google SRE Book cap. 3, § Forming Your Error Budget].
> 
> • Consumo del presupuesto: si un problema hace fallar una fracción de las consultas esperadas, esa fracción se descuenta del presupuesto trimestral. El ejemplo del corpus es un SLO de 99,999 % en el que una falla del 0,0002 % gasta el 20 % del presupuesto [Google SRE Book cap. 3, § Forming Your Error Budget].
> 
> • Condición para lanzar: mientras la disponibilidad medida esté por encima del SLO, se pueden seguir publicando nuevas versiones [Google SRE Book cap. 3, § Forming Your Error Budget].
> 
> • Incumplimiento aceptado: no se exige cumplir el SLO el 100 % del tiempo, sino que se permite un presupuesto de error, es decir, una tasa a la que el SLO puede incumplirse, que se controla diaria o semanalmente [Google SRE Book cap. 4, § Defining Objectives].
> 
> • Límite de la evidencia: los fragmentos no describen con detalle qué medidas se toman cuando el presupuesto se agota ni qué ocurre tras un incumplimiento puntual de un 99,9 %. No encontré evidencia sobre esto en el corpus de la asignatura.

## 2. ¿Por qué se recomienda no fijar un SLO del 100 % y cuántos problemas trae?

*Propósito:* Segunda pregunta del mismo patrón, con la corrección · `trace_id` 9d3f31a0e752 · 2026-12-02T22:11:07+00:00 · latencia total 9779 ms

- vía **clasificador (corrige R2)** → tipo `definicion` → acción **RAG** (confianza 0.85)
- RAG k=4, mejor puntaje 0.8385 ([Google SRE Book cap. 3, § Forming Your Error Budget]), evidencia=True (umbral 0.76)
- few-shot clasificacion: tipo + tema: temas ['sre'], ejemplos ['def-04', 'def-05', 'def-03']
- generador claude-haiku-5-5: 3819/1263 tokens, 5983 ms

**Respuesta:**

> Un SLO (service level objective) es un valor objetivo o rango de valores para un nivel de servicio que mide un SLI [Google SRE Book cap. 4, § Objectives]. Los fragmentos no tratan el caso del 100 % de forma explícita, pero sí advierten contra los absolutos.
> 
> • Requisito irreal: al fijar metas absolutas, como estar "siempre" disponible, el requisito no es realista [Google SRE Book cap. 4, § Choosing Targets].
> • Costo de diseño y operación: incluso un sistema que se acerque a esos ideales tardará mucho en diseñarse y construirse, y será caro de operar [Google SRE Book cap. 4, § Choosing Targets].
> • Exceso innecesario: probablemente resultaría innecesariamente mejor de lo que los usuarios necesitan para estar satisfechos [Google SRE Book cap. 4, § Choosing Targets].
> • Dependencia no deseada: si el rendimiento real supera mucho al SLO declarado, los usuarios terminan dependiendo de ese rendimiento actual [Google SRE Book cap. 4, § SLOs Set Expectations].
> • Ajuste de metas: no conviene fijar un objetivo según el rendimiento actual, porque puede atar el sistema a esfuerzos heroicos para cumplirlo [Google SRE Book cap. 4, § Choosing Targets].
> 
> Sobre el presupuesto de error de un SLO del 100 %, no encontré evidencia sobre esto en el corpus de la asignatura. El ejemplo del corpus usa un SLO de 99.999 %, con un presupuesto de fallo de 0.001 % por trimestre [Google SRE Book cap. 3, § Forming Your Error Budget].

## 3. ¿Cuántos minutos de caída permite un SLA de 99,9 % al mes?

*Propósito:* Control de regresión: un cálculo real debe seguir yendo a la herramienta por R2 · `trace_id` a679e4b0fae9 · 2026-12-02T22:11:16+00:00 · latencia total 2554 ms

- vía **regla R2** → tipo `calculo` → acción **HERRAMIENTA** (confianza 1.0)
- herramienta `downtime_permitido` con {"disponibilidad": "99,9 %", "periodo": "mes"} → ok
- few-shot clasificacion: tipo + tema: temas ['downtime_permitido'], ejemplos ['calc-02', 'calc-06', 'calc-01']
- generador claude-haiku-5-5: 1289/136 tokens, 900 ms

**Respuesta:**

> Caída permitida: 43 min 48 s al mes (43.8 min).
> 
> • Fórmula: caída = (1 − 0.999) × 730 h
> • Datos: disponibilidad 99.9 %, periodo de un mes.
> • Convención: mes = 730 h (año / 12).
> • Equivalencias de la calculadora: 2628 s, 0.73 h.
> • Nueves: 3.
