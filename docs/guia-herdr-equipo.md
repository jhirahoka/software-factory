# Despertar el equipo de un proyecto en Herdr

Pasos de uso para abrir los agentes de la fábrica en Herdr y dejarlos listos para un proyecto (p. ej. `example8`).

Las reglas de pestañas y agentes están en [orquestador.agent.md](../.github/agents/orquestador.agent.md), sección «Ejecución en Herdr», y en el [README](../README.md), sección «Ejecución de agentes en Herdr». Esta guía solo describe los pasos.

Los marcadores `<...>` son placeholders: se sustituyen por valores de la sesión actual.

## Antes de empezar

- Herdr debe estar abierto (`herdr-app`). Los terminales los mantiene `hc` y siguen vivos si se cierra la ventana.
- Los IDs de espacios, pestañas, paneles y terminales son **temporales**. Obtenlos en cada sesión con `herdr-app ls` y `hc ls --table`. No reutilices IDs de sesiones anteriores ni los supongas.
- La carpeta del proyecto (`path` en `projects.json`, p. ej. `..\projects\example8`, relativa a la fábrica) debe existir y contener `.github\agents\`, o los agentes no se encontrarán. Si falta, repórtalo al orquestador como bloqueo: no la crees ni copies agentes sin confirmación del usuario.
- La especificación debe estar aclarada (ver [Bloqueo sin especificación](#bloqueo-sin-especificación)). `example8` no tiene especificación: solo puede abrirse la fase 1-3.

## 1. Inspección inicial

```powershell
herdr-app status     # ventana, espacio y pestaña enfocados; "errors" debe estar vacío
herdr-app ls         # espacios, pestañas y terminales abiertos
herdr-app commands   # comandos disponibles y sus argumentos; consultar antes de usar "do"
hc ls --table        # agentes vivos, su ubicación (espacio / pestaña) y su estado
```

Antes de abrir nada, comprueba si ya existe el agente o la pestaña del proyecto. Si existe, reutilízalo: no dupliques agentes ni abras otra instancia del orquestador.

## 2. Apertura del espacio y las pestañas por fases

Abre solo la fase en curso. Avanza a la siguiente pestaña cuando la fase anterior haya producido su resultado esperado.

Crea una pestaña en el espacio del proyecto:

```powershell
herdr-app do tab.new --space "<ID_ESPACIO>" --name "<NOMBRE_PESTAÑA>" --folder "<CARPETA_PROYECTO>" --argv '<ARGV_JSON>' --focus false
```

Para añadir un agente a un panel existente, divide ese panel en lugar de crear otra pestaña:

```powershell
herdr-app do pane.split --direction right --pane "<ID_PANEL>" --argv '<ARGV_JSON>'
```

`pane.split` no admite `--folder`: comprueba con `hc read <TERMINAL_AGENTE>` que el agente arrancó en la carpeta del proyecto. Si no es así, repórtalo al orquestador y no continúes.

Reglas:

- Una pestaña por grupo de fases, con el nombre de la tabla de `orquestador.agent.md`.
- Un agente por panel.
- Si el espacio del proyecto no existe, créalo con `space.new` (`--name`, `--folder`, `--tab`, `--argv`).

## 3. argv por agente

Todos los agentes se inician desde la carpeta del repositorio del proyecto, con el inicio explícito (alternativo al inicio por defecto), que fija agente, modo y nombre:

```powershell
copilot --agent <AGENTE> --autopilot --yolo --name <AGENTE>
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

El orquestador no se abre en otra instancia: su terminal es el de la pestaña principal.

## 4. Instrucciones iniciales con `hc send`

Tras arrancar cada agente, comprueba con `hc read <TERMINAL_AGENTE>` que su programa está listo. Después envíale las instrucciones iniciales:

```powershell
hc send <TERMINAL_AGENTE> "<INSTRUCCIÓN_INICIAL>"
```

`hc send` pega el texto y pulsa Enter. Una instrucción inicial válida indica:

- El agente y el proyecto.
- Que lea `.github\agents\<AGENTE>.agent.md` y la especificación aclarada en `.specs\<NNN-nombre>\`. Para `analista-requisitos` sin especificación, indica en su lugar que levante los requisitos con el usuario y plantee preguntas; no inventes requisitos en la instrucción.
- Que trabaje solo en su fase.
- Que remita bloqueos y solicitudes de permiso al orquestador con `hc send <TERMINAL_ORQUESTADOR>`.

`documentador-codigo` no tiene shell: no uses `hc send` con él. Sus pendientes y bloqueos llegan en su informe final al agente que lo llamó.

## Bloqueo sin especificación

Antes de abrir cualquier fase posterior a la 3, comprueba que existe en `.specs\` una carpeta `<NNN-nombre>\` con la especificación aclarada, sin preguntas abiertas.

Si no existe o tiene preguntas abiertas:

- Abre solo la pestaña `1-3 Requisitos y especificación` con `analista-requisitos`.
- No abras las pestañas de planificación ni de fases posteriores.
- El orquestador informa el bloqueo al usuario y espera su respuesta. No asume respuestas.

## 5. Verificación final

1. `herdr-app status`: `errors` vacío.
2. `herdr-app ls`: existen las pestañas de las fases abiertas, con un agente por panel y sin duplicados.
3. `hc ls --table`: cada agente aparece en su pestaña (`<espacio> / <pestaña>`) con estado vivo, sin errores.
4. `hc read <TERMINAL_AGENTE>`: el agente muestra la instrucción inicial recibida.
5. Si el nombre de una pestaña no coincide exactamente con la tabla del orquestador (acentos, p. ej.), repórtalo al orquestador. No lo renombres sin confirmación.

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
   herdr-app do tab.close --id <ID_PESTAÑA> --confirmed true
   ```

   Esto finaliza todos los terminales de la pestaña, incluidos los de todos sus paneles.
4. Verifica con `herdr-app ls` y `hc ls --table` que las pestañas y agentes del equipo ya no aparecen y que el resto sigue intacto.

No cierres:

- La sesión principal (pestaña del orquestador) ni pestañas o procesos ajenos al equipo.
- Herdr ni el espacio completo.
