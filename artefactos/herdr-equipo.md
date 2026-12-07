# Despertar el equipo de un proyecto en Herdr

Pasos de uso para abrir los agentes de la fábrica en Herdr y dejarlos listos para un proyecto (p. ej. `example8`).

Las reglas de pestañas y agentes están en [orquestador.agent.md](../.github/agents/orquestador.agent.md), sección «Ejecución en Herdr», y en el [README](../README.md), sección «Ejecución de agentes en Herdr». Esta guía solo describe los pasos.

Los marcadores `<...>` son placeholders: se sustituyen por valores de la sesión actual.

## Antes de empezar

- Herdr debe estar abierto (`herdr-app`). Los terminales los mantiene `hc` y siguen vivos si se cierra la ventana.
- Los IDs de espacios, pestañas, paneles y terminales son **temporales**. Obtenlos en cada sesión con `herdr-app ls` y `hc ls --table`. No reutilices IDs de sesiones anteriores ni los supongas.
- Herdr despierta el equipo de agentes de la fábrica y espera a que estén listos en el contexto del proyecto. La carpeta del proyecto (`path` en `projects.json`, p. ej. `..\projects\example8`, relativa a la fábrica) solo debe existir; no necesita `.github\agents\` y no se copian allí las definiciones de agentes.

## 1. Inspección inicial

```powershell
herdr-app status     # ventana, espacio y pestaña enfocados; "errors" debe estar vacío
herdr-app ls         # espacios, pestañas y terminales abiertos
herdr-app commands   # comandos disponibles y sus argumentos; consultar antes de usar "do"
hc ls --table        # agentes vivos, su ubicación (espacio / pestaña) y su estado
```

Antes de abrir nada, comprueba si ese agente ya está abierto en una pestaña del proyecto. Si existe, reutiliza la pestaña: no dupliques agentes ni abras otra instancia del orquestador.

## 2. Apertura del espacio y las pestañas por agente

Abre solo los agentes de la fase en curso. Cada agente tiene su propia pestaña, aunque varios participen en la misma fase. Avanza a la siguiente fase cuando la anterior haya producido su resultado esperado.

### Preparar todo el equipo y dejarlo en espera

Si el usuario pide despertar a todos los agentes antes de asignar o aclarar una especificación, puedes abrir o reutilizar una pestaña para cada agente único de la tabla de la sección 3. El orquestador permanece en su pestaña principal; no abras otra instancia. Reutiliza la única pestaña de `documentador-codigo` también para la fase 11.

Envía a cada agente que admita mensajes una instrucción explícita de espera, por ejemplo:

```text
El equipo está preparado en espera. No inicies tu fase, no redactes ni supongas una especificación, y no crees planes, tareas, pruebas ni cambios. Espera a que el usuario asigne y aclare la especificación y a que el orquestador te indique explícitamente tu fase. Se mantienen todas las compuertas SDLC/TDD y aprobaciones.
```

Esta preparación solo deja los agentes disponibles; no inicia requisitos, planificación ni ninguna otra fase. No inventes una especificación. Cuando el usuario asigne y aclare una, continúa con la apertura y ejecución normal por fases, respetando todas las compuertas.

`documentador-codigo` es la excepción: no le envíes mensajes con `hc send`; inicia o reutiliza su pestaña y déjalo sin asignación, en espera.

En PowerShell, usa pares `--argumento valor` para `herdr-app do`. Pasa `--argv` y `--props` como JSON entre comillas simples; duplica las barras invertidas de las rutas dentro del JSON. Escribe los booleanos como `false` sin comillas y los IDs como cadenas.

Si el espacio aún no existe, créalo con una pestaña y un agente inicial:

```powershell
$projectFolder = 'C:\ruta\al\proyecto'
$agentArgv = '["copilot","--agent","analista-requisitos","--autopilot","--yolo","--name","analista-requisitos"]'
herdr-app do space.new --name "example8" --folder $projectFolder --tab "analista-requisitos" --argv $agentArgv --focus false
```

Si el espacio ya existe, crea allí la pestaña del agente:

```powershell
herdr-app do tab.new --space "<ID_ESPACIO>" --name "analista-requisitos" --folder $projectFolder --argv $agentArgv --focus false
```

Para iniciar otro agente, crea otra pestaña con el nombre de ese agente; no lo añadas como panel de un agente existente:

```powershell
$architectArgv = '["copilot","--agent","arquitecto","--autopilot","--yolo","--name","arquitecto"]'
herdr-app do tab.new --space "<ID_ESPACIO>" --name "arquitecto" --folder $projectFolder --argv $architectArgv --focus false
```

`pane.split` no se usa para iniciar agentes. Puede dividir un panel para mostrar un mod en un panel contiguo. Este ejemplo usa `file-explorer`, instalado en esta máquina y sin propiedades adicionales:

```powershell
herdr-app do pane.split --direction right --pane "<ID_PANEL>" --mod "file-explorer"
```

Si el mod requiere propiedades, pásalas como objeto JSON con `--props`; sus claves dependen del mod:

```powershell
herdr-app do pane.split --direction right --pane "<ID_PANEL>" --mod "<MOD_INSTALADO>" --props '{"file":"C:\\ruta\\archivo.md"}'
```

El `--pane` omitido usa el panel enfocado. Obtén los IDs reales con `herdr-app ls`; no los inventes ni reutilices de otra sesión. Comprueba con `hc read --lines 50 "<TERMINAL_AGENTE>"` que el agente arrancó en la carpeta del proyecto. Si no es así, repórtalo al orquestador y no continúes.

Reglas:

- Una pestaña por agente, con el nombre del agente indicado en `orquestador.agent.md`.
- No compartas pestañas entre agentes ni dupliques un agente ya abierto.
- Si el espacio del proyecto no existe, créalo con `space.new` (`--name`, `--folder`, `--tab`, `--argv`).

## 3. argv por agente

Todos los agentes se inician desde la carpeta del repositorio del proyecto, con el inicio explícito (alternativo al inicio por defecto), que fija agente, modo y nombre:

```powershell
copilot --agent "<AGENTE>" --autopilot --yolo --name "<AGENTE>"
```

`--autopilot --yolo` aprueba herramientas automáticamente, pero no exime de la confirmación explícita del usuario para commits, push y PR (ver README).

En `--argv` se pasa como JSON:

| Agente | argv (`--argv`) |
|---|---|
| `analista-requisitos` | `["copilot","--agent","analista-requisitos","--autopilot","--yolo","--name","analista-requisitos"]` |
| `arquitecto` | `["copilot","--agent","arquitecto","--autopilot","--yolo","--name","arquitecto"]` |
| `pruebas-unitarias` | `["copilot","--agent","pruebas-unitarias","--autopilot","--yolo","--name","pruebas-unitarias"]` |
| `desarrollador-angular` | `["copilot","--agent","desarrollador-angular","--autopilot","--yolo","--name","desarrollador-angular"]` |
| `documentador-codigo` | `["copilot","--agent","documentador-codigo","--autopilot","--yolo","--name","documentador-codigo"]` |
| `documentador` | `["copilot","--agent","documentador","--autopilot","--yolo","--name","documentador"]` |
| `qa` | `["copilot","--agent","qa","--autopilot","--yolo","--name","qa"]` |
| `revisor` | `["copilot","--agent","revisor","--autopilot","--yolo","--name","revisor"]` |
| `devops` | `["copilot","--agent","devops","--autopilot","--yolo","--name","devops"]` |

El orquestador no se abre en otra instancia.

## 4. Instrucciones iniciales con `hc send`

Tras arrancar cada agente, comprueba con `hc read` que su programa está listo. Después envíale las instrucciones iniciales con `hc send`:

```powershell
hc read --lines 50 "<TERMINAL_AGENTE>"
hc send "<TERMINAL_AGENTE>" 'Lee la especificación aclarada y trabaja solo en la fase asignada.'
```

`hc send` pega el texto y pulsa Enter. Una instrucción inicial válida indica:

- El agente y el proyecto.
- Que lea la especificación aclarada en `<factory-root>\.specs\<NNN-nombre>\`, con la ruta absoluta de la raíz de la fábrica (no del proyecto). Si el usuario asignó explícitamente a `analista-requisitos` el levantamiento de requisitos y aún no hay especificación, indícale que consulte al usuario y plantee preguntas; no inventes requisitos en la instrucción.
- Que escriba las especificaciones solo en `<factory-root>\.specs\`, nunca en el proyecto.
- Que trabaje solo en su fase.
- Que remita bloqueos y solicitudes de permiso al orquestador con `hc send "<TERMINAL_ORQUESTADOR>"`.

Para esperar a que termine el turno actual del agente y luego leer su salida:

```powershell
hc wait "<TERMINAL_AGENTE>"
hc read --lines 50 "<TERMINAL_AGENTE>"
```

También se puede combinar el envío con la espera usando `hc send --wait "<TERMINAL_AGENTE>" '<TEXTO>'`. `hc wait --children all` espera a que terminen los agentes auxiliares propios; `hc wait --children any` devuelve la siguiente novedad o mensaje. No uses `wait` para comprobar que un programa acaba de arrancar: primero inspecciona su pantalla con `hc read`.

`documentador-codigo` no tiene shell: no uses `hc send` con él. Sus pendientes y bloqueos llegan en su informe final al agente que lo llamó.

## Bloqueo sin especificación aclarada

Antes de ejecutar cualquier fase posterior a la 3, comprueba que existe en `<factory-root>\.specs\` una carpeta `<NNN-nombre>\` con la especificación aclarada, sin preguntas abiertas.

Si no existe o tiene preguntas abiertas, no ejecutes ninguna fase. En el flujo normal, abre solo la pestaña `analista-requisitos`; el orquestador informa el bloqueo al usuario y espera su respuesta. No asumas respuestas.

Si el usuario pidió preparar todo el equipo, puedes abrir o conservar también las demás pestañas, pero deja todos los agentes en espera con la instrucción anterior. No asignes trabajo ni permitas que comiencen planificación o fases posteriores por estar ya abiertos.

## 5. Verificación final

1. `herdr-app status`: `errors` vacío.
2. `herdr-app ls`: cada agente de las fases abiertas tiene su propia pestaña, con el nombre del agente y sin duplicados.
3. `hc ls --table`: cada agente aparece en su pestaña (`<espacio> / <pestaña>`) con estado vivo, sin errores.
4. `hc read --lines 50 "<TERMINAL_AGENTE>"`: el agente muestra la instrucción inicial recibida.
5. Si el nombre de una pestaña no coincide exactamente con el nombre del agente en la tabla del orquestador, repórtalo al orquestador. No lo renombres sin confirmación.

Al terminar, anota qué agentes están listos y cuáles están bloqueados.

No cierres terminales (`hc kill`, `tab.close`) para «reiniciar» un agente sin confirmación del usuario.

## 6. Cierre del equipo

Solo cuando el usuario haya pedido **expresamente** cerrar el equipo.

1. Identifica en vivo qué cerrar (los IDs son temporales, no reutilices los de sesiones anteriores):

   ```powershell
   herdr-app ls
   hc ls --table
   ```

   Selecciona únicamente las pestañas del equipo del proyecto (nombres de la tabla del orquestador y agentes de la sección 3).
2. Si algún agente está trabajando, hay trabajo pendiente o el origen de una pestaña o terminal es dudoso, **no interrumpas ni cierres**. Resuelve el alcance con el usuario o comunica el bloqueo al llamador (orquestador, con `hc send`).
3. Cierra cada pestaña seleccionada, una a una:

   ```powershell
   herdr-app do tab.close --id "<ID_PESTAÑA>" --confirmed true
   ```

   Esto finaliza todos los terminales de la pestaña, incluidos los de todos sus paneles.
4. Verifica con `herdr-app ls` y `hc ls --table` que las pestañas y agentes del equipo ya no aparecen y que el resto sigue intacto.

No cierres:

- La sesión principal (pestaña del orquestador) ni pestañas o procesos ajenos al equipo.
- Herdr ni el espacio completo.
