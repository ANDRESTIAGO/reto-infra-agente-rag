# Análisis de la medición de recuperación v1 (2026-11-30)

Resultado oficial (k = 4 declarado antes de medir): **hits@4 = 19/20 (95 %)**.
Complemento: hits@1 = 10/20, hits@3 = 18/20, hits@5 = 19/20. Tabla completa en `retrieval_report.md`.

## Único fallo: E02 — nube privada vs. nube comunitaria (NIST SP 800-145, p. 7)

Fragmentos recuperados en su lugar:

1. NIST SP 800-207 (Zero Trust), p. 52 — 0,818
2. RFC 8446 (TLS 1.3), p. 155, Apéndice E — 0,810
3. Nygard (ADR), § More Reading — 0,809
4. RFC 8446 (TLS 1.3), p. 160, Apéndice E — 0,799

**Diagnóstico.** La pregunta está en español y la fuente en inglés. La palabra "privada" se acerca semánticamente a
contextos de *private key* y *private network* (TLS, Zero Trust), mientras que el fragmento correcto de NIST 800-145 p. 7
mezcla modelos de servicio y de despliegue en un mismo bloque denso, lo que diluye su vector.

**Por qué no se corrige ahora.** El conjunto de evaluación y el criterio están congelados (`eval-freeze-v1`): ajustar el
sistema mirando este fallo y volver a medir sobre las mismas preguntas inflaría el resultado. Si más adelante se mejora
la recuperación (por ejemplo, búsqueda híbrida con palabras clave + vectores, o reescritura de la consulta al inglés),
se reportará como **medición v2**, conservando esta v1, y se validará primero con preguntas de desarrollo.

## Observación sobre hits@1 (10/20)

En varias preguntas el primer resultado es de la fuente correcta pero de otra página/sección cercana, o de otra fuente
que también trata el tema (por ejemplo, NIST 800-34 tiene varias páginas sobre sitios alternos). Con k = 4 el
generador recibe el fragmento correcto en 19 de 20 casos, que es lo que importa para responder con cita.
