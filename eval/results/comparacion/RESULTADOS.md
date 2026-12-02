# Resultados — comparación con banco y sin banco

Modelo claude-haiku-5-5 · contexto congelado 2026-12-02T17:33:48+00:00 · criterio declarado en `eval/README.md` (tag `eval-freeze-v1`) y operacionalizado en `PROTOCOLO.md`.

Celdas: 1 cumple · 0 no cumple · — no aplica.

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

## Resumen

| Versión | Criterios cumplidos | Puntaje | Tokens de entrada (prom.) | Tokens de salida (prom.) | Latencia del generador (prom.) |
|---|---|---|---|---|---|
| A — sin banco | 29/32 | 91% | 1,625 | 537 | 2.63 s |
| B — banco por clasificación (tipo + tema) | 32/32 | 100% | 2,498 | 581 | 2.76 s |

Promedios sobre las respuestas redactadas por el modelo (las guardas responden sin modelo).

**Costo del few-shot (B − A):** +873 tokens de entrada por respuesta (+54%) y +0.12 s de latencia media del generador.

## Motivos de los criterios automáticos no cumplidos

Ninguno: C2, C3 y C5 se cumplieron en todas las respuestas de ambas versiones.

Los motivos de los 0 manuales (C1, C4) están en `calificacion_manual_notas.md`.
