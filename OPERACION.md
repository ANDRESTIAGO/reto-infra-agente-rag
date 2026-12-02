# Operación local: encender y apagar todo

Guía para usar el agente **en el equipo de desarrollo (Windows 11)** y dejarlo
apagado para que no consuma recursos ni dinero cuando no se usa.

> Todos los comandos se ejecutan en **PowerShell**, desde la carpeta del repositorio:
> `cd "...\PARCIAL\reto-infra-agente-rag"`

## Qué consume recursos y cuándo

| Pieza | Qué consume | ¿Cobra dinero? |
|---|---|---|
| **Docker Desktop** (y su máquina virtual WSL) | La mayor parte de la RAM (unos 2 GB o más) | No |
| **Contenedor Qdrant** (base vectorial) | ~100–300 MB de RAM | No |
| **Proceso del bot** (Python + modelo de embeddings e5) | ~1 GB de RAM; la CPU solo trabaja al responder | No |
| **API de Anthropic** (Claude Haiku) | Nada mientras nadie escribe | **Sí, solo por mensaje** (≈ USD 0,001–0,002 por pregunta) |
| **Telegram** | — | No |
| **VPS AWS Lightsail** (`agente-infra-ti`, 4 GB) | Corre 24/7 con el bot | **Sí: USD 24/mes** (cobro por hora con tope mensual), **encendida o detenida**; solo deja de cobrar al **eliminarla** |

Conclusión: con el bot apagado **no hay gasto en dinero**. Apagar Docker Desktop
libera la mayor parte de la memoria.

---

## Encender

1. **Abrir Docker Desktop** y esperar a que el motor esté listo:

   ```powershell
   Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
   ```

   Está listo cuando este comando responde sin error (puede tardar 30–60 s):

   ```powershell
   docker info --format "{{.ServerVersion}}"
   ```

2. **Levantar Qdrant y el bot**. Hay dos formas; usar **solo una** a la vez.

   **Forma A — todo en Docker (igual que en el VPS, recomendada):**

   ```powershell
   docker compose up -d --build
   ```

   Comprobar: `docker compose ps` debe mostrar `qdrant` y `agente` en estado `Up`.
   El registro del bot se ve con `docker compose logs -f agente` (Ctrl + C deja de mirarlo, no lo apaga).

   **Forma B — bot con Python local (para desarrollar):** levantar solo Qdrant y
   arrancar el bot en una ventana que quede abierta:

   ```powershell
   docker compose up -d qdrant
   ```

   ```powershell
   .\.venv\Scripts\python.exe -m app.bot.telegram_bot
   ```

3. **Probar:** el bot está listo cuando su registro muestra `Modelo de embeddings cargado; bot listo.`
   Enviar `/start` a **@agente_infra_ti_bot** en Telegram.

> Si el índice está vacío (primera vez o volumen borrado), con Qdrant encendido:
> `docker compose run --rm agente sh -c "python -m app.rag.ingest && python -m app.rag.index"`

> ⚠️ Solo puede haber **una** copia del bot encendida con el mismo token. Si hay dos,
> Telegram responde `409 Conflict`. Antes de arrancarlo, verificar que no esté corriendo
> en otra ventana (ver «Comprobar que todo está apagado»).

---

## Apagar

1. **Detener el bot y Qdrant (forma A, Docker)** — los datos del índice **se conservan**:

   ```powershell
   docker compose stop
   ```

   **Forma B:** en la ventana del bot, pulsar **Ctrl + C** y luego `docker compose stop`.
   Si se arrancó en segundo plano y no hay ventana, detenerlo así (solo afecta al bot):

   ```powershell
   Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object CommandLine -like '*app.bot.telegram_bot*' | ForEach-Object { Stop-Process -Id $_.ProcessId }
   ```

2. **Cerrar Docker Desktop** (clic derecho en la ballena de la bandeja → *Quit Docker Desktop*)
   y apagar la máquina virtual de WSL para liberar la RAM:

   ```powershell
   wsl --shutdown
   ```

### No hacer

- **No** usar `docker compose down -v`: la opción `-v` **borra el volumen con el índice**.
  Si ocurre, se reconstruye con `.\.venv\Scripts\python.exe -m app.rag.index` (con Qdrant encendido).
- **No** cerrar solo la ventana de Docker Desktop: queda corriendo en la bandeja.

### Opcional: que Docker no arranque solo con Windows

Docker Desktop → *Settings* → *General* → desmarcar
**«Start Docker Desktop when you sign in to your computer»**.
Además, Qdrant y el agente tienen `restart: unless-stopped`: si se apagan con
`docker compose stop` no vuelven a arrancar solos; si Docker se cierra con ellos
encendidos, **se levantarán (y el bot volverá a responder) la próxima vez que se abra
Docker Desktop**. Por eso conviene apagar siempre con `docker compose stop` primero.

---

## Comprobar que todo está apagado

```powershell
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object CommandLine -like '*app.bot.telegram_bot*'
```

No debe mostrar nada (el bot está apagado).

```powershell
docker ps
```

Debe fallar con un error de conexión (Docker apagado) o no listar `qdrant` ni `agente`.

En Telegram, el bot no responde a `/start`.

---

## Protección extra de gasto (recomendado)

En la consola de Anthropic (*Settings → Limits*) se puede fijar un **límite de gasto mensual**
para la API key. Así, aunque el bot quede encendido por error, el gasto tiene techo.

## Servidor en AWS Lightsail (producción)

Desde el 2026-12-01 el bot corre **permanentemente** en el VPS `agente-infra-ti`
(Ubuntu, 2 vCPU / 4 GB / 80 GB, Virginia us-east-1), en `~/reto-infra-agente-rag`.

> ⚠️ Con el bot en el VPS, **no encender el bot en el PC** (forma A o B): dos copias
> con el mismo token producen `409 Conflict` en Telegram.

**Conectarse:** consola de Lightsail → instancia → *Connect* → *Connect using SSH*. Luego:

```bash
cd ~/reto-infra-agente-rag
```

| Tarea | Comando (en el VPS) |
|---|---|
| Ver estado | `docker compose ps` |
| Ver registro del bot | `docker compose logs -f --tail 50 agente` (Ctrl + C sale sin apagarlo) |
| Actualizar a la última versión del repo | `git pull && docker compose up -d --build` |
| Reconstruir el índice | `docker compose run --rm agente sh -c "python -m app.rag.ingest && python -m app.rag.index"` |
| Pausar el bot (no ahorra dinero en AWS; sí en Anthropic) | `docker compose stop` |
| Volver a encenderlo | `docker compose up -d` |

Tras un reinicio del servidor, Docker arranca solo y los contenedores vuelven
(`restart: unless-stopped`), salvo que se hayan detenido con `docker compose stop`.

### Costos del VPS (fuente oficial, consultada el 2026-12-01)

- La instancia se cobra **por hora, con tope del precio mensual** del plan (USD 24/mes).
- **Se cobra encendida o detenida** («charged only when they're in the running or stopped
  state», [FAQ de Lightsail](https://aws.amazon.com/lightsail/faq/)). **Detener no ahorra**.
- Los snapshots cuestan aparte (USD 0,05 por GB-mes, [precios](https://aws.amazon.com/lightsail/pricing/)).
- Se paga con los créditos de AWS (plan Free; la cuenta se cierra el **13-feb-2027** o al
  agotarse los créditos).
- Alerta de presupuesto `alerta-reto-infra`: USD 30/mes, aviso al 80 %, créditos excluidos.

### Apagar definitivamente (después de la sustentación)

1. Si se quieren conservar las trazas, copiarlas antes desde `~/reto-infra-agente-rag/traces`
   (al borrar la instancia se pierden).
2. Consola de Lightsail → instancia `agente-infra-ti` → **Delete** → confirmar.
   Esto **borra el servidor y su disco** y detiene el cobro.
3. Verificar en Lightsail que no queden **IP estáticas** ni **snapshots** (cobran aparte).
4. En GitHub → repositorio → *Settings* → *Deploy keys*: borrar la llave
   «VPS Lightsail agente-infra-ti (solo lectura)».
5. En Telegram (@BotFather) y en la consola de Anthropic se pueden revocar el token y la API key.
