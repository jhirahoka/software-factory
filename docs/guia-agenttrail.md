# Guía rápida de agenttrail

Cómo preparar y arrancar agenttrail en el repositorio `factory`.

## Requisitos previos

- **Node.js 20 o superior** (el paquete declara `node >=20`). `npm` y `npx` vienen con Node.js.
- Una carpeta de proyecto local. Git es opcional, igual que `PLAN.md`.
- Conexión a internet la primera vez que `npx` descarga el paquete desde npm.
- Opcional: Claude Code o Codex. agenttrail lee sus logs locales si existen; no hace falta instalar nada más para ver sesiones.

Comprueba las versiones:

```powershell
node --version
npm --version
```

`node --version` debe devolver `v20` o superior.

## Instalación

agenttrail no necesita instalación global. `npx` descarga la versión publicada en npm y la ejecuta; la primera llamada la descarga y las siguientes usan la caché de npx.

Para reproducir el mismo entorno, fija la versión documentada aquí (`0.4.1`):

```powershell
npx --yes agenttrail@0.4.1 init
```

Si fijas la versión, úsala en todos los comandos: los hooks apuntan a la copia que ejecutó `init`, así que mezclar versiones obliga a repetir `init`.

> El README del paquete indica que Windows no está probado en sus comprobaciones automáticas (solo Linux y macOS). Esta guía describe el uso en Windows que se usa en este repo.

## Verificación

Tras `init`, desde la raíz del repo:

```powershell
Test-Path .\PLAN.md
Test-Path .\.claude\settings.local.json
Select-String -Path .\AGENTS.md, .\CLAUDE.md -Pattern '<!-- agenttrail -->'
Select-String -Path .\.gitignore -Pattern '^\.agenttrail/'
```

Esperado: `True` en los dos primeros comandos, una coincidencia en `AGENTS.md`, otra en `CLAUDE.md` y una en `.gitignore`.

Después, arranca el servidor (ver [Arranque diario](#arranque-diario)) y, en otra pestaña o panel:

```powershell
curl.exe -s http://127.0.0.1:5330/whoami
```

Esperado: JSON con `"repoPath"` igual a la raíz del repo. Si 5330 lo ocupa otro tablero, agenttrail usa el siguiente puerto libre; cambia el puerto de `curl` por el que muestra la consola (`http://localhost:<puerto>`). Si ya hay un tablero para este repo, agenttrail lo indica y termina sin arrancar otro.

## Primeros pasos

Desde la raíz del repo:

```powershell
npx --yes agenttrail init
```

Genera o actualiza `AGENTS.md`, `CLAUDE.md` y `PLAN.md`, y los hooks en `.claude\settings.local.json`. En una terminal interactiva pregunta si conectar los hooks (`[Y/n]`). Para responder sí a todo sin preguntas, añade `--yes` (o `-y`) después de `init`:

```powershell
npx --yes agenttrail init --yes
```

`init` es seguro de repetir: no sobrescribe un `PLAN.md` existente, no duplica el bloque de `AGENTS.md` o `CLAUDE.md` si ya está y no duplica los hooks. Al terminar, la consola muestra un prompt para que tu agente reescriba `PLAN.md`; la sección [Regenerar PLAN.md](#regenerar-planmd) explica el proceso.

> Los hooks apuntan a la caché `npm-cache\_npx`. Si esa caché se borra, hay que repetir `init`.

## Arranque diario

En Windows, abre una pestaña o panel dedicado de Herdr en la raíz del repo y ejecuta:

```powershell
npx --yes agenttrail . --no-open
```

El proceso corre en primer plano y muestra la URL local, normalmente `http://localhost:5330`. Abre esa URL manualmente en el navegador; `--no-open` evita el intento automático de abrirlo, que puede fallar en Windows. `--no-open` también omite el asistente de configuración: si falta `PLAN.md`, el arranque solo avisa y no escribe en el repo. Deja abierta la pestaña de Herdr mientras uses agenttrail.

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
