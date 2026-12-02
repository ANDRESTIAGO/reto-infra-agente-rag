# Protocolo de la comparación con banco y sin banco (Ruta 2)

> Escrito el 2026-12-02 **antes de generar cualquier respuesta**. Pone en práctica el criterio declarado y
> congelado en [`eval/README.md`](../../README.md) (tag `eval-freeze-v1`), sin cambiarlo. Código:
> [`eval/compare_fewshot.py`](../../compare_fewshot.py); pruebas de los criterios automáticos: `tests/test_compare.py`.

## 1. Versiones

| Versión | Bloque de ejemplos | Todo lo demás |
|---|---|---|
| **A** | ninguno (`FEWSHOT_MODE=off`) | igual |
| **B** | 3 ejemplos del banco elegidos por clasificación: tipo + tema (`FEWSHOT_MODE=classification`, decisión 17) | igual |

La versión C (selección por similitud) es opcional y no forma parte de esta medición.

## 2. Condiciones (solo varía el bloque de ejemplos)

1. **Mismas preguntas:** las 10 de `eval/comparison_questions.json` (congeladas).
2. **Mismo contexto, congelado una vez** (`congelar` → `contexto.json`): para cada pregunta se ejecuta **una sola vez**
   la lógica de decisión real (`decidir`), la búsqueda (k = 4, umbral 0,76) o la calculadora. Las dos versiones
   reciben **la misma decisión, los mismos 4 fragmentos y el mismo resultado de la calculadora**. Si la decisión
   fuera distinta de la ruta esperada, se registra tal cual y no se corrige.
3. **Mismo prompt de sistema** (`prompts.SISTEMA`) y mismas instrucciones del tipo (`INSTRUCCIONES_POR_TIPO`).
4. **Mismo modelo y ajustes:** Claude Haiku 5.5, `effort` low, máximo 4 096 tokens. **Una respuesta por versión
   y pregunta** (no se repite para elegir la mejor).
5. **Guardas:** si una guarda responde sin modelo (sin evidencia, faltan datos, error de cálculo), el texto fijo es
   idéntico en A y B y se califica igual.

## 3. Criterios aplicables

| Criterio | Aplica a |
|---|---|
| C1 Estructura | todas |
| C2 Citación | ruta RAG con evidencia (se entregaron fragmentos al modelo) |
| C3 Herramienta | ruta herramienta con cálculo correcto |
| C4 Fidelidad | ruta RAG (con o sin evidencia) |
| C5 Idioma y extensión | todas |

Puntaje de cada versión = criterios cumplidos ÷ criterios aplicables. Se reportan además los tokens de entrada y de
salida y la latencia del generador.

## 4. Criterios automáticos (script)

- **C2 Citación** cumple si: (a) toda cita con forma `[Fuente, ubicación]` es **exactamente** la etiqueta de uno de
  los fragmentos entregados; (b) toda viñeta o paso numerado tiene al menos una cita; (c) hay al menos una cita, salvo
  que la respuesta declare «No encontré evidencia». Las frases de apertura y de cierre fuera de viñetas no se exigen.
- **C3 Herramienta** cumple si: (a) aparecen los valores principales de la calculadora (`disponibilidad_total`,
  `disponibilidad`, `caida_legible`, `objetivo`; los mismos que verifica `check_bank.py`); (b) ningún porcentaje de
  la respuesta es ajeno a la entrada o la salida de la calculadora (se admite el complemento 100 − x).
  **Tolerancia de redondeo declarada:** ninguna en los dígitos; solo se acepta coma o punto decimal y el espacio
  opcional antes de «%».
- **C5 Idioma y extensión** cumple si: (a) ≤ 250 palabras contando todo el texto, citas incluidas (separadas por
  espacios); (b) español: más palabras funcionales del español que del inglés, sin contar las citas.

## 5. Criterios manuales a ciegas (C1 y C4)

- `calificar` genera `hoja_a_ciegas.md`: por pregunta, el texto, los fragmentos o el resultado de la calculadora, y las
  dos respuestas como **X** e **Y** en **orden aleatorio** (semilla aleatoria guardada en `clave_NO_ABRIR.json`).
- Califica **el estudiante**, con 1/0 en `calificacion_manual.csv`, sin abrir `clave_NO_ABRIR.json` ni
  `respuestas.json` hasta terminar. Las definiciones de C1 y C4 están al inicio de la hoja.
- `tabla` une la planilla con la clave y los criterios automáticos y escribe `RESULTADOS.md`.

## 6. Qué no mide

No mide conocimiento factual (lo aporta el corpus del RAG). Con 10 preguntas y una respuesta por versión, una
diferencia de 1–2 criterios puede deberse a la variación del modelo; se reporta como observación, no como prueba
estadística.
