# Guía rápida de agenttrail

Cómo preparar y arrancar agenttrail en el repositorio `factory`.

## Primera vez

Desde la raíz del repo:

```powershell
npx --yes agenttrail init
```

Genera o actualiza `AGENTS.md`, `CLAUDE.md` y `PLAN.md`, y los hooks en `.claude\settings.local.json`.

> Los hooks apuntan a la caché `npm-cache\_npx`. Si esa caché se borra, hay que repetir `init`.

## Arranque diario

En Windows, abre una pestaña o panel dedicado de Herdr en la raíz del repo y ejecuta:

```powershell
npx --yes agenttrail . --no-open
```

El proceso corre en primer plano y muestra la URL local, normalmente `http://localhost:5330`. Abre esa URL manualmente en el navegador; `--no-open` evita el intento automático de abrirlo, que puede fallar en Windows. Deja abierta la pestaña de Herdr mientras uses agenttrail.

## Apagar agenttrail

Usa estos pasos en Windows (PowerShell) desde la raíz del repo. Solo las acciones marcadas como **requieren confirmación** modifican algo; el resto es de lectura.

### 1. Comprobar qué está activo

Puerto del servidor HTTP (5330):

```powershell
Get-NetTCPConnection -LocalPort 5330 -State Listen -ErrorAction SilentlyContinue | Select-Object LocalPort, State, OwningProcess
```

Si no devuelve nada, el servidor no está escuchando. Si devuelve un `OwningProcess`, ese es el PID a revisar. Confirma qué proceso es antes de tocarlo:

```powershell
Get-CimInstance Win32_Process -Filter "ProcessId=<PID>" | Select-Object ProcessId, ParentProcessId, Name, CommandLine
```

Procesos `node` cuya línea de comando menciona agenttrail:

```powershell
Get-CimInstance Win32_Process -Filter "Name='node.exe'" | Where-Object { $_.CommandLine -match 'agenttrail' } | Select-Object ProcessId, ParentProcessId, CommandLine
```

Tareas programadas relacionadas:

```powershell
Get-ScheduledTask | Where-Object { $_.TaskName -match 'agenttrail' -or $_.Description -match 'agenttrail' } | Select-Object TaskName, TaskPath, State
```

> Hay procesos `node` que no son de agenttrail (por ejemplo, plugins de Stream Deck). **No** cierres procesos `node` por nombre; identifica siempre el PID con los comandos anteriores.

### 2. Detener una espera o programación

Si agenttrail se lanzó desde una tarea programada, detén primero su ejecución (sustituye el nombre y la ruta por los que devolvió el paso 1):

```powershell
Stop-ScheduledTask -TaskName "<nombre>" -TaskPath "<ruta>"
```

**Requiere confirmación:** deshabilitar la tarea (`Disable-ScheduledTask`) cambia la configuración del equipo. Hazlo solo si el usuario lo pide explícitamente.

### 3. Detener el servidor HTTP

1. **Preferido:** si corre en primer plano en un panel o pestaña de Herdr, detenlo desde ese panel con `Ctrl+C`.
2. **Si no responde:** detén el PID identificado en el paso 1. **Requiere confirmación explícita del usuario** indicando el PID.

```powershell
Stop-Process -Id <PID>
```

Usa `-Force` solo si el proceso sigue vivo tras el intento anterior, y también con confirmación explícita:

```powershell
Stop-Process -Id <PID> -Force
```

Si el PID tiene un proceso padre (`npx` o `cmd`) que sigue activo tras cerrar el hijo, revísalo con el mismo procedimiento: confirma el PID y pide confirmación antes de detenerlo.

### 4. Verificar que el puerto ya no escucha

```powershell
if (Get-NetTCPConnection -LocalPort 5330 -State Listen -ErrorAction SilentlyContinue) { 'Puerto 5330: sigue escuchando' } else { 'Puerto 5330: libre' }
```

Comprobación adicional por HTTP (debe fallar con código `000`, es decir, sin conexión):

```powershell
curl.exe -s -o NUL -w "%{http_code}" http://localhost:5330
```

Si el puerto sigue en uso, repite el paso 1 para identificar el PID actual y no asumas que es el anterior.

### Efectos sobre el repositorio

- Apagar agenttrail no modifica el código ni el historial de Git. No ejecutes `git reset` ni `git checkout` como parte del apagado.
- Las tareas marcadas `[~]` en `PLAN.md` quedan como estaban al cerrar. Si la sesión terminó sin completarlas, pide al owner que decida si pasan a `[ ]` o `[!]`; no las cambies sin su confirmación.
- Borrar la caché de npx es destructivo y requiere confirmación explícita (ver [Limpiar la caché](#limpiar-la-caché)).

## Regenerar PLAN.md

`PLAN.md` sigue la convención de `AGENTS.md` y `CLAUDE.md`:

- Componentes con identificador `{#id}`.
- Marcas de estado: `[ ]` pendiente, `[~]` en curso, `[x]` hecho, `[!]` bloqueado.
- Sección `## decisions`.

Para regenerarlo, pide al agente que lea la sección «agenttrail plan convention» y reescriba `PLAN.md` verificando el contenido contra el código.

## Git

`.gitignore` solo ignora `.agenttrail/`.

## Limpiar la caché

Para borrar la caché de npx, elimina `%LOCALAPPDATA%\npm-cache\_npx`. Esto rompe los hooks hasta que se repita `npx --yes agenttrail init`.
