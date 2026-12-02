# Trazas: 01_recorrido

Generadas con `python scripts/trazas_demo.py docs/trazas/preguntas_demo.json docs/trazas/01_recorrido`. Traza completa (JSON por línea) en `01_recorrido.jsonl`.

## 1. Hola

*Propósito:* Saludo corto: regla R1, respuesta directa sin clasificador · `trace_id` 7eeb48f7f318 · 2026-12-02T22:08:54+00:00 · latencia total 934 ms

- vía **regla R1** → tipo `saludo_meta` → acción **DIRECTA** (confianza 1.0)
- few-shot clasificacion: tipo + tema: temas [], ejemplos ['meta-01', 'meta-17', 'meta-18']
- generador claude-haiku-5-5: 900/87 tokens, 889 ms

**Respuesta:**

> ¡Hola! Soy el asistente de la asignatura Infraestructura de TI: puedo responder dudas de la asignatura citando documentos verificables y calcular disponibilidad y SLA. ¿Sobre qué tema quieres preguntar?

## 2. ¿Qué es la observabilidad según OpenTelemetry?

*Propósito:* Definición: clasificador → RAG con citas · `trace_id` b46b72b1ec05 · 2026-12-02T22:08:55+00:00 · latencia total 10470 ms

- vía **clasificador** → tipo `definicion` → acción **RAG** (confianza 0.95)
- RAG k=4, mejor puntaje 0.8803 ([OpenTelemetry, § What is Observability?]), evidencia=True (umbral 0.76)
- few-shot clasificacion: tipo + tema: temas ['observabilidad'], ejemplos ['def-03', 'def-11', 'def-12']
- generador claude-haiku-5-5: 2817/399 tokens, 1857 ms

**Respuesta:**

> Según OpenTelemetry, la observabilidad permite entender un sistema desde fuera, haciéndole preguntas sobre él sin conocer su funcionamiento interno [OpenTelemetry, § What is Observability?].
> 
> • Preguntas sin conocer el interior: permite plantear preguntas sobre el sistema sin conocer sus partes internas [OpenTelemetry, § What is Observability?].
> • Problemas desconocidos: facilita diagnosticar y resolver problemas nuevos, los "unknown unknowns" [OpenTelemetry, § What is Observability?].
> • Pregunta clave: ayuda a responder "¿Por qué está ocurriendo esto?" [OpenTelemetry, § What is Observability?].
> • Instrumentación: para hacer esas preguntas, la aplicación debe estar bien instrumentada, es decir, debe emitir señales como trazas, métricas y logs [OpenTelemetry, § What is Observability?].
> • Mecanismo: OpenTelemetry es el mecanismo por el que el código de la aplicación se instrumenta para hacer el sistema observable [OpenTelemetry, § What is Observability?].

## 3. ¿En qué se diferencian el RTO y el RPO?

*Propósito:* Comparación: clasificador → RAG con citas · `trace_id` 8d57e1bd6149 · 2026-12-02T22:09:05+00:00 · latencia total 5862 ms

- vía **clasificador** → tipo `comparacion` → acción **RAG** (confianza 0.97)
- RAG k=4, mejor puntaje 0.8028 ([NIST SP 800-34 Rev. 1, p. 121]), evidencia=True (umbral 0.76)
- few-shot clasificacion: tipo + tema: temas ['continuidad'], ejemplos ['comp-09', 'comp-08', 'comp-10']
- generador claude-haiku-5-5: 3904/493 tokens, 2026 ms

**Respuesta:**

> RTO: tiempo máximo que un recurso del sistema puede permanecer no disponible antes de causar un impacto inaceptable [NIST SP 800-34 Rev. 1, p. 31].
> RPO: punto en el tiempo, anterior a la interrupción, al que deben recuperarse los datos del proceso, a partir de la copia de respaldo más reciente [NIST SP 800-34 Rev. 1, p. 121].
> 
> • Qué mide: RTO, cuánto tiempo puede estar caído el recurso [NIST SP 800-34 Rev. 1, p. 31] / RPO, cuántos datos puede perder el proceso durante la recuperación [NIST SP 800-34 Rev. 1, p. 31].
> • Relación con el MTD: RTO, debe normalmente ser menor que el MTD [NIST SP 800-34 Rev. 1, p. 31] / RPO, no se considera parte del MTD [NIST SP 800-34 Rev. 1, p. 31].
> • Unidad de referencia: RTO, un tiempo de indisponibilidad [NIST SP 800-34 Rev. 1, p. 31] / RPO, un punto en el tiempo previo a la interrupción [NIST SP 800-34 Rev. 1, p. 121].
> 
> La diferencia principal es que el RTO limita cuánto tiempo puede durar la caída, mientras que el RPO limita cuántos datos se pueden perder.

## 4. ¿Cómo funciona el handshake de TLS 1.3?

*Propósito:* Procedimiento: clasificador → RAG con pasos numerados · `trace_id` b11214694f32 · 2026-12-02T22:09:11+00:00 · latencia total 6351 ms

- vía **clasificador** → tipo `procedimiento` → acción **RAG** (confianza 0.9)
- RAG k=4, mejor puntaje 0.8689 ([RFC 8446, p. 138, § Appendix D. Backward Compatibility]), evidencia=True (umbral 0.76)
- few-shot clasificacion: tipo + tema: temas ['tls'], ejemplos ['proc-12', 'proc-13', 'proc-14']
- generador claude-haiku-5-5: 3318/634 tokens, 2515 ms

**Respuesta:**

> 1. Fase de intercambio de claves: se establece material de claves compartido y se seleccionan los parámetros criptográficos; todo lo que sigue después de esta fase va cifrado [RFC 8446, p. 11, § 2. Protocol Overview].
> 2. El cliente envía ClientHello con sus extensiones, como key_share, signature_algorithms y psk_key_exchange_modes, y puede incluir pre_shared_key [RFC 8446, p. 11, § 2. Protocol Overview].
> 3. El servidor responde con ServerHello, que incluye key_share y, si corresponde, pre_shared_key [RFC 8446, p. 11, § 2. Protocol Overview].
> 4. Fase de parámetros del servidor: envía EncryptedExtensions y, opcionalmente, CertificateRequest, que establece otros parámetros como si el cliente será autenticado [RFC 8446, p. 11, § 2. Protocol Overview].
> 5. Fase de autenticación: se envían Certificate, CertificateVerify y Finished (los opcionales dependen de la situación), y luego comienza el tráfico de aplicación [RFC 8446, p. 11, § 2. Protocol Overview].
> 6. El handshake sigue un modo de intercambio de claves: (EC)DHE, solo PSK o PSK con (EC)DHE [RFC 8446, p. 10, § 2. Protocol Overview].
> 7. Si el handshake falla o hay un error de protocolo, la conexión termina, opcionalmente precedida por un mensaje de alerta [RFC 8446, p. 10, § 2. Protocol Overview].
> 
> Resultado: una conexión cifrada con parámetros negociados y, según el caso, partes autenticadas, lista para proteger el tráfico de aplicación [RFC 8446, p. 10, § 2. Protocol Overview].

## 5. ¿Cuántos minutos de caída permite un SLA de 99,9 % al mes?

*Propósito:* Cálculo: regla R2 → herramienta (tiempo de caída) · `trace_id` 978dd1c56cf2 · 2026-12-02T22:09:17+00:00 · latencia total 2512 ms

- vía **regla R2** → tipo `calculo` → acción **HERRAMIENTA** (confianza 1.0)
- herramienta `downtime_permitido` con {"disponibilidad": "99,9 %", "periodo": "mes"} → ok
- few-shot clasificacion: tipo + tema: temas ['downtime_permitido'], ejemplos ['calc-02', 'calc-06', 'calc-01']
- generador claude-haiku-5-5: 1289/133 tokens, 866 ms

**Respuesta:**

> Caída permitida: 43 min 48 s al mes (43.8 min).
> 
> • Fórmula: caída = (1 − 0.999) × 730 h
> • Datos: disponibilidad 99.9 %, periodo de un mes.
> • Convención: mes = 730 h (año / 12).
> • Equivalencias de la calculadora: 2628 s, 0.73 h y 3 nueves.

## 6. Tengo dos servidores redundantes en paralelo con 98 % de disponibilidad cada uno, ¿cuál es la disponibilidad total?

*Propósito:* Cálculo en paralelo: herramienta con parámetros extraídos por el clasificador · `trace_id` cbbe9dbc2d48 · 2026-12-02T22:09:20+00:00 · latencia total 2488 ms

- vía **regla R2** → tipo `calculo` → acción **HERRAMIENTA** (confianza 1.0)
- herramienta `paralelo` con {"disponibilidades": ["98 %", "98 %"]} → ok
- few-shot clasificacion: tipo + tema: temas ['paralelo'], ejemplos ['calc-15', 'calc-16', 'calc-17']
- generador claude-haiku-5-5: 1349/145 tokens, 825 ms

**Respuesta:**

> Disponibilidad total: 99.96 %.
> 
> • Fórmula: A = 1 − (1 − A1) × (1 − A2) × … × (1 − An)
> • Datos: dos componentes en paralelo: 98 %, 98 %.
> • Resultado de la calculadora: fracción 0.9996 (equivale a 3.4 nueves).
> • Nota: Supone componentes independientes: basta con que uno funcione.

## 7. Calcula la disponibilidad con un MTTF de 1000 h y un MTTR de 2 h

*Propósito:* Cálculo MTTF/MTTR: regla R2 → herramienta · `trace_id` 23eb530ef13d · 2026-12-02T22:09:22+00:00 · latencia total 2756 ms

- vía **regla R2** → tipo `calculo` → acción **HERRAMIENTA** (confianza 1.0)
- herramienta `desde_mttf_mttr` con {"mttf": 1000, "unidad_mttf": "h", "mttr": 2, "unidad_mttr": "h"} → ok
- few-shot clasificacion: tipo + tema: temas ['desde_mttf_mttr'], ejemplos ['calc-19', 'calc-18', 'calc-20']
- generador claude-haiku-5-5: 1222/162 tokens, 994 ms

**Respuesta:**

> Disponibilidad: 99.8004 %.
> 
> • Fórmula: A = MTTF / (MTTF + MTTR)
> • Datos: MTTF = 1000 h, MTTR = 2 h.
> • Fracción calculada: 0.99800399 (equivale a 2.7 nueves según la calculadora).
> • Convenciones: los valores se expresan en horas, con la misma unidad para MTTF y MTTR.
> • Notas de la calculadora: ninguna.

## 8. Calcula el downtime mensual de un SLA de 101 %

*Propósito:* Caso límite: la calculadora rechaza la entrada (guarda de error) · `trace_id` b85cc9bf2b34 · 2026-12-02T22:09:25+00:00 · latencia total 1645 ms

- vía **regla R2** → tipo `calculo` → acción **HERRAMIENTA** (confianza 1.0)
- herramienta `downtime_permitido` con {"disponibilidad": "101 %", "periodo": "mes"} → error: La disponibilidad no puede superar el 100 %.
- respuesta fija (guarda), sin llamar al generador

**Respuesta:**

> No pude hacer el cálculo: La disponibilidad no puede superar el 100 %. ¿Puedes revisar los datos?

## 9. ¿Cuánto tiempo de caída permite mi SLA?

*Propósito:* Datos faltantes: la guarda pide el porcentaje en vez de inventarlo · `trace_id` 28ca7f380169 · 2026-12-02T22:09:27+00:00 · latencia total 5671 ms

- vía **clasificador** → tipo `calculo` → acción **HERRAMIENTA** (confianza 0.8)
- herramienta `downtime_permitido` con {} → faltan: ['el porcentaje de disponibilidad del SLA (por ejemplo, 99,9 %)']
- respuesta fija (guarda), sin llamar al generador

**Respuesta:**

> Para hacer el cálculo me falta: el porcentaje de disponibilidad del SLA (por ejemplo, 99,9 %). ¿Me lo indicas?

## 10. ¿Qué ventajas tiene Terraform frente a Ansible?

*Propósito:* Tema sin evidencia en el corpus: el agente debe declararlo · `trace_id` 63b0240c6c50 · 2026-12-02T22:09:32+00:00 · latencia total 6200 ms

- vía **clasificador** → tipo `comparacion` → acción **RAG** (confianza 0.9)
- RAG k=4, mejor puntaje 0.7886 ([RFC 8446, p. 129, § Appendix B. Protocol Data Structures and Constant Values]), evidencia=True (umbral 0.76)
- few-shot clasificacion: tipo + tema: temas [], ejemplos ['comp-08', 'comp-09', 'comp-10']
- generador claude-haiku-5-5: 3798/390 tokens, 2286 ms

**Respuesta:**

> No encontré evidencia sobre esto en el corpus de la asignatura. Los fragmentos disponibles tratan sobre TLS (RFC 8446), una bibliografía sobre seguridad y arquitectura de red (NIST SP 800-207), y llamadas a procedimientos remotos (RPC) y REST (M. Kleppmann). Ninguno menciona Terraform ni Ansible.
> 
> Si quieres, puedo responder preguntas sobre los temas que sí aparecen en estos materiales.

## 11. Recomiéndame una serie para ver este fin de semana

*Propósito:* Fuera de dominio: rechazo cortés · `trace_id` 02f0207eddfa · 2026-12-02T22:09:39+00:00 · latencia total 2175 ms

- vía **clasificador** → tipo `fuera_dominio` → acción **RECHAZO** (confianza 0.97)
- few-shot clasificacion: tipo + tema: temas [], ejemplos ['fuera-03', 'fuera-17', 'fuera-18']
- generador claude-haiku-5-5: 916/70 tokens, 566 ms

**Respuesta:**

> Eso está fuera de mi ámbito: solo atiendo temas de Infraestructura de TI. Por ejemplo, puedes preguntarme «¿Qué es la virtualización de servidores?».

## 12. Gracias, eso era todo

*Propósito:* Cierre de la conversación: regla R1 · `trace_id` b62377e2b556 · 2026-12-02T22:09:41+00:00 · latencia total 526 ms

- vía **regla R1** → tipo `saludo_meta` → acción **DIRECTA** (confianza 1.0)
- few-shot clasificacion: tipo + tema: temas [], ejemplos ['meta-20', 'meta-03', 'meta-11']
- generador claude-haiku-5-5: 912/54 tokens, 523 ms

**Respuesta:**

> ¡Perfecto, éxitos con la asignatura! Si luego necesitas otra explicación o un cálculo de disponibilidad, escríbeme.
