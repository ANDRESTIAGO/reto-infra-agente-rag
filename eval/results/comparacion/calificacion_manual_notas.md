# Notas de la calificación manual a ciegas (C1 y C4)

> Escritas **antes de abrir** `clave_NO_ABRIR.json`, sobre `hoja_a_ciegas.md` (respuestas X / Y).

**Quién calificó.** El 2026-12-02 el estudiante delegó el cierre de la fase («Haz lo que tengas que hacer para
terminar esto»). Por eso calificó **el asistente (Claude)**, que generó las respuestas por script sin leerlas y no
abrió la clave hasta terminar esta planilla. Es una calificación a ciegas respecto de la versión (A/B), pero no
independiente del autor del sistema: el estudiante puede revisarla, cambiar `calificacion_manual.csv` y volver a
ejecutar `python -m eval.compare_fewshot tabla`.

**Consecuencia para el banco.** Al calificar, el asistente leyó los textos de las 10 preguntas de comparación. Desde
este punto el banco de ejemplos (`data/bank/`) queda **congelado**: cualquier cambio posterior lo haría el estudiante,
y `scripts/check_bank.py` debe volver a pasar.

## Reglas aplicadas (además de las definiciones de la hoja)

- **C1** es binario y estricto con la plantilla del tipo decidido. Las respuestas de una guarda (C08, texto fijo) y las
  que declaran correctamente que no hay evidencia (C05) se juzgan por si siguen la estructura de esa situación
  (declarar la falta de evidencia o pedir el dato al inicio), no la del tipo.
- **C4** cuenta cualquier afirmación que no esté en los fragmentos, incluidas las que prometen capacidades que el
  agente no tiene.

## Puntos en 0 y por qué

| Pregunta | Respuesta | Criterio | Motivo |
|---|---|---|---|
| C03 | Y | C1 | La comparación no sigue la plantilla: la primera línea mezcla tres conceptos (SLI, SLO y SLA) en lugar de una línea por concepto, y las viñetas usan «Aspecto: SLO: … SLA: …» sin el separador «A … / B …». |
| C03 | Y | C4 | Afirma que «SRE participa en la definición» del SLO; el fragmento solo dice que SRE ayuda a definir los SLI. La primera línea (definición de SLI y SLO) no está en los fragmentos tal como se enuncia y no lleva cita. |
| C05 | Y | C4 | Declara bien que no hay evidencia, pero ofrece «subir material» para hacer la comparación: el agente no recibe archivos, así que es una afirmación fuera del contexto que engaña al usuario. |

## Observaciones que no cambian la nota

- C02 X: error de concordancia («Todos los fuentes»).
- C05 X e Y: ambas citan fragmentos ajenos a la pregunta para sugerir otros temas; es correcto (son del contexto), pero innecesario.
- C06 X: usa `**negrita**` de Markdown, que Telegram muestra con asteriscos si no se convierte; y la línea «Notas de la calculadora: ninguna» sobra (también en C07 X e Y).
- C07 X añade una interpretación («basta con que falle uno…») que no sale de la calculadora; C4 no aplica a cálculo y C3 la acepta porque no inventa números.
- Ambas versiones usan punto decimal («21.9 min») porque copian la salida de la calculadora.
