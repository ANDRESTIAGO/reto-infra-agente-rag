# Evidencias

Índice de las evidencias que pide el documento del reto, con dónde verificar cada una. Las capturas de pantalla van
en [`docs/evidencia/`](evidencia/) (ver la lista al final).

## 1. Uso del RAG

| Evidencia | Dónde |
|---|---|
| Corpus y lista de fuentes (20 documentos públicos, licencia y huella SHA-256) | [`data/SOURCES.md`](../data/SOURCES.md) |
| Ingesta citable: PDF por página, HTML por sección, 1 334 fragmentos de ~400 tokens | `app/rag/`, pruebas `tests/test_extract.py`, `tests/test_chunking.py` |
| Recuperación medida: **hits@4 = 19/20** (k declarado = 4) | [`eval/results/retrieval_report.md`](../eval/results/retrieval_report.md), análisis del fallo en `retrieval_analysis.md` |
| Respuestas con cita `[documento, página o sección]` | trazas 2, 3 y 4 de [`docs/trazas/01_recorrido.md`](trazas/01_recorrido.md) |
| Citas verificadas por script (toda cita existe entre los fragmentos entregados) | criterio C2 de la comparación: 10/10 en [`RESULTADOS.md`](../eval/results/comparacion/RESULTADOS.md) |
| Guarda sin evidencia (no usa conocimiento propio) | traza 10 de `01_recorrido.md` y C05 de la comparación |

## 2. Uso de la herramienta propia (calculadora de disponibilidad y SLA)

| Evidencia | Dónde |
|---|---|
| Código y fórmulas (`Decimal`, mes = 730 h, 5 operaciones) | [`app/tools/sla.py`](../app/tools/sla.py), sección del [README](../README.md#herramienta-propia-calculadora-de-disponibilidad-y-sla) |
| Validación y casos límite (41 pruebas, valores contrastados con las diapositivas, el SRE Book y AWS) | `tests/test_sla.py` |
| Ejecutada por el agente: caída permitida, paralelo, MTTF/MTTR | trazas 5, 6 y 7 de `01_recorrido.md` |
| Caso límite (101 %) rechazado y dato faltante pedido, sin inventar | trazas 8 y 9 de `01_recorrido.md` |
| Números reproducidos sin alterar (criterio C3) | C06 y C07 en `RESULTADOS.md` |

## 3. Integración con Telegram

- Bot `@agente_infra_ti_bot`, Bot API con **long polling** ([`app/bot/telegram_bot.py`](../app/bot/telegram_bot.py)).
- Indicador de progreso: la acción `typing` se reenvía cada 4 s. Capturado el 2026-12-01 a las 22:52 (hora de
  Colombia) contra el bot del VPS: Telegram muestra «••• typing» bajo el nombre del bot.
- Pruebas contra el VPS (2026-12-01, 23:15–23:22): RAG sobre confianza cero con citas de NIST SP 800-207
  (traza `03feb1577312`), paralelo 2 × 99,5 % = 99,9975 % (traza `7a9cb9fcc526`), rechazo fuera de dominio
  (traza `5c95f2162a57`) y `/start` respondido tras reiniciar el servidor.
- Prueba local del 2026-11-30 (fase F5): definición con citas del SRE Book, cálculo de 99,9 % al mes = 43 min 48 s y
  rechazo de una pregunta de fútbol.

## 4. Despliegue en el VPS

| Evidencia | Detalle |
|---|---|
| Servidor | AWS Lightsail `agente-infra-ti`, us-east-1, Ubuntu 24.04, 2 vCPU / 4 GB, swap de 2 GB |
| Acceso al código | Deploy key **de solo lectura** registrada solo en este repositorio |
| Corpus idéntico | Fuente no redistribuible descargada en el VPS con la **misma huella SHA-256**; `--verify` 20/20 |
| Índice | 1 334 fragmentos (igual que en el equipo local) |
| Reinicio | `sudo reboot` → `agente` y `qdrant` volvieron solos (*Up 6 minutes*), `/start` respondido sin intervención |
| Incidente corregido | `traces/` con dueño `root` bloqueaba respuestas en Linux → commit `c354858` (la traza ya no bloquea la respuesta) |
| Versión actual | ver la salida de abajo |

Salida en el VPS del 2026-12-02, tras desplegar el selector tipo + tema (`git pull && docker compose up -d --build`):

```text
ubuntu@ip-172-26-15-41:~/reto-infra-agente-rag$ git log --oneline -1 && docker compose ps
a344ecc (HEAD -> main, origin/main, origin/HEAD) feat(fewshot): selección por clasificación tipo + tema (decisión 17)
NAME                             IMAGE                      COMMAND                  SERVICE   CREATED         STATUS         PORTS
reto-infra-agente-rag-agente-1   reto-infra-agente:latest   "python -m app.bot.t…"   agente    7 seconds ago   Up 4 seconds
reto-infra-agente-rag-qdrant-1   qdrant/qdrant:v1.20.2      "./entrypoint.sh"        qdrant    14 hours ago    Up 13 hours    127.0.0.1:6333->6333/tcp, 6334/tcp
```

## 5. Few-shot dinámico y comparación

| Evidencia | Dónde |
|---|---|
| Banco de 120 ejemplos por tipo, versionado | [`data/bank/`](../data/bank/), verificación `scripts/check_bank.py` |
| Criterio de clasificación (tipo + tema) | [`app/agent/fewshot.py`](../app/agent/fewshot.py), campo `fewshot` de cada traza |
| Criterio de comparación declarado antes de medir | [`eval/README.md`](../eval/README.md) (tag `eval-freeze-v1`) y [`PROTOCOLO.md`](../eval/results/comparacion/PROTOCOLO.md) |
| Tabla de las 10 preguntas con banco y sin banco | [`RESULTADOS.md`](../eval/results/comparacion/RESULTADOS.md) |

## 6. Capturas (2026-12-02, bot en el VPS con el commit `28ca0b0`)

Tomadas por el estudiante entre las 17:19 y las 17:22 (hora de Colombia). En las de AWS se taparon el nombre y el
número de la cuenta y las direcciones IP; las de Telegram no muestran datos personales.

| Archivo | Qué demuestra |
|---|---|
| [`telegram_typing.png`](evidencia/telegram_typing.png) | Indicador de progreso: «••• typing» bajo el nombre del bot mientras procesa «¿Qué es el modelo de confianza cero según NIST?». Arriba, la respuesta corregida a la pregunta del SLO (17:19). |
| [`telegram_rag.png`](evidencia/telegram_rag.png) | RAG: definición de confianza cero con 6 citas a NIST SP 800-207 (p. 4, 10 y 11). |
| [`telegram_calculo.png`](evidencia/telegram_calculo.png) | Herramienta: 99,9 % al mes → **43 min 48 s**, con fórmula, mes = 730 h, equivalencias y nueves. |
| [`telegram_rechazo_y_correccion_r2.png`](evidencia/telegram_rechazo_y_correccion_r2.png) | Rechazo fuera de dominio (mundial de fútbol) con sugerencia de pregunta válida, y la **decisión corregida**: «¿Qué pasa si no se cumple un SLO de 99,9 %?» ahora va al RAG y responde con citas del SRE Book (antes pedía «qué quieres calcular», ver [`docs/trazas/`](trazas/README.md)). |
| [`vps_compose_ps.png`](evidencia/vps_compose_ps.png) | Consola SSH de Lightsail: reconstrucción de la imagen, `28ca0b0`, `agente` y `qdrant` en *Up*, Qdrant solo en `127.0.0.1`. |
| [`lightsail_instancia.png`](evidencia/lightsail_instancia.png) | Instancia `agente-infra-ti`: Ubuntu, 4 GB RAM, 2 vCPU, 80 GB SSD, Virginia (us-east-1a), *Running*, chequeos de sistema e instancia *Passed*. |

![Indicador «typing»](evidencia/telegram_typing.png)
![Respuesta RAG con citas](evidencia/telegram_rag.png)
![Cálculo de disponibilidad](evidencia/telegram_calculo.png)
![Rechazo y decisión corregida](evidencia/telegram_rechazo_y_correccion_r2.png)
![VPS: docker compose ps](evidencia/vps_compose_ps.png)
![Instancia en Lightsail](evidencia/lightsail_instancia.png)

**Observaciones de las capturas** (no cambian el cumplimiento):

- `telegram_rag.png` muestra «(\*zero trust\*, ZT)»: el modelo usó cursiva de Markdown con un asterisco y el bot no
  la convierte al HTML de Telegram. Es un defecto de formato menor.
- La pregunta corregida se respondió dos veces (17:19 y 17:22) con redacciones distintas pero la misma ruta (RAG) y
  las mismas fuentes: la decisión es estable aunque el texto varíe.
- La consola de Lightsail recomienda actualizaciones de seguridad del sistema (el aviso de PHP no aplica: la imagen
  no usa PHP). Se puede aplicar `sudo apt update && sudo apt upgrade -y` antes de la sustentación, sin pasar a otra
  versión de Ubuntu.
