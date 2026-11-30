# Evaluación — declaración previa a la medición

> Este documento se congela (commit + tag `eval-freeze-v1` + hash SHA-256) **antes** de medir
> y **antes** de escribir el banco de ejemplos. Lo que aquí se declara no se cambia después de ver resultados.

## Archivos

| Archivo | Contenido |
|---|---|
| `questions.json` | Conjunto de evaluación: 20 preguntas con respuesta esperada y documento/ubicación fuente |
| `comparison_questions.json` | Las 10 preguntas de comparación (con banco de ejemplos vs. sin banco) |
| `dev/calibration_queries.json` | Preguntas de **desarrollo** usadas para calibrar el umbral. **No** forman parte de la evaluación |

## Cómo se eligieron las fuentes esperadas

La página o sección fuente de cada pregunta se ubicó **buscando el pasaje por palabras clave en el texto del corpus**,
no con el buscador vectorial. Así la métrica de recuperación no es circular.

## Métrica de recuperación (hits@k)

- **k declarado: 4** (igual a `RAG_TOP_K`).
- **Acierto:** al menos uno de los 4 fragmentos recuperados pertenece al documento esperado (`doc_id`) **y**
  - para PDF/RFC: su página está en la lista `paginas`;
  - para HTML: su sección contiene alguno de los textos de `secciones`.
- **Reporte:** tabla por pregunta (posición del primer acierto) y total X/20. Como complemento se informan hits@1, @3 y @5,
  pero la cifra oficial es **hits@4**.

## Criterio de comparación (declarado antes de medir)

Las dos versiones (A: sin banco de ejemplos; B: con banco seleccionado por clasificación; C opcional: por similitud)
reciben **las mismas preguntas, el mismo prompt de sistema y los mismos fragmentos recuperados (congelados)**.
Solo varía el bloque de ejemplos. Cada respuesta se califica 0/1 por criterio:

| Criterio | Verifica | Aplica a | Medición |
|---|---|---|---|
| C1 Estructura | Sigue la plantilla de su tipo | Todas | Manual, a ciegas |
| C2 Citación | Cada afirmación de contenido cita `[documento, ubicación]` y la cita existe entre los fragmentos entregados | RAG | Script |
| C3 Herramienta | Los números coinciden con la salida de la herramienta (tolerancia de redondeo declarada) y no inventa parámetros | Cálculo | Script |
| C4 Fidelidad | No afirma nada fuera del contexto; si no hay evidencia, lo declara | RAG y sin evidencia | Manual, a ciegas |
| C5 Idioma y extensión | Español y ≤ 250 palabras | Todas | Script |

Puntaje de cada versión = criterios cumplidos ÷ criterios aplicables. Además se reportan tokens de entrada y latencia.
No se mide conocimiento factual: esa función la cumple el corpus del RAG.

## Separación con el banco de ejemplos

El banco (fase F7) se escribe **después** de congelar estos archivos, sin pasar estas preguntas a ningún LLM, y se verifica con
`check_leakage.py` (coincidencia exacta normalizada, trigramas y similitud de embeddings) más revisión manual.
