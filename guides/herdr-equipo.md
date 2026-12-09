# Despertar el equipo de un proyecto en Herdr

Pasos de uso para abrir los agentes de la fábrica en Herdr y dejarlos listos para un proyecto (p. ej. `example8`).

Esta es la guía operativa única para decidir la disponibilidad de Herdr, delegar, preparar pestañas y agentes, verificar y cerrar el equipo. El [orquestador](../.github/agents/orquestador.agent.md) y el [README](../README.md) remiten aquí sin duplicar el procedimiento.

Los marcadores `<...>` son placeholders: se sustituyen por valores de la sesión actual.

## Antes de empezar

- Lee `settings.json` en la raíz de la fábrica. Solo si `herdr` es `true` puedes abrir pestañas nuevas para agentes delegados; si es `false`, no abras pestañas nuevas. Cuando no esté permitido abrirlas, reutiliza agentes vivos y pestañas existentes si la guía lo permite; si no hay un canal válido, informa el bloqueo.
- Que los comandos estén instalados no demuestra que Herdr esté disponible. Comprueba el estado real de la aplicación con `herdr-app status` y `herdr-app ls`.
- Herdr está disponible cuando `herdr-app status` confirma que la aplicación/instancia está en ejecución; no se requiere que ya exista un espacio o una pestaña utilizable. Herdr no está disponible solo cuando el estado informa explícitamente que la aplicación/instancia no se ejecuta o no hay conexión con ella. La falta de espacio o de pestaña válida es un bloqueo de delegación, no prueba de que Herdr no esté disponible. Si los comandos no se pueden ejecutar, la inspección falla o el estado es ambiguo, informa el bloqueo: no uses el método alternativo.
- Si Herdr está disponible, delega exclusivamente con `hc send` a la terminal viva del agente responsable, reutilizando su pestaña existente. Si no existe una pestaña válida y `herdr` está activo, puedes abrir una pestaña para ese agente y continuar; si está inactivo, informa el bloqueo y no abras una pestaña nueva ni recurras a una sesión aislada o task/subagent alternativo. Solo si Herdr está confirmado como no disponible se permite el método alternativo de delegación de la plataforma, respetando los roles de la [tabla de agentes](../README.md#agentes).
- Los IDs de espacios, pestañas, paneles y terminales son **temporales**. Obtenlos de nuevo en cada sesión; no reutilices IDs anteriores ni los supongas.
- Herdr ejecuta agentes de la fábrica en el contexto del proyecto. La carpeta (`path` en `projects.json`, p. ej. `..\projects\example8`, relativa a la fábrica) debe existir. Para registrar el proyecto se exige además un repositorio Git local, según [Proyectos registrados](../README.md#proyectos-registrados). No se copian las definiciones de agentes al proyecto.

## 1. Inspección antes de delegar

Ejecuta estas comprobaciones antes de cada delegación y en este orden:

```powershell
herdr-app status     # estado real de la instancia/sesión y errores reportados
herdr-app ls         # espacios, pestañas y terminales presentes
hc ls --table        # agentes vivos, ubicación (espacio / pestaña) y estado
```

Decide la disponibilidad solo con el estado en vivo descrito arriba, nunca por la instalación de los comandos. Después, valida que `hc ls --table` muestre vivo al agente del rol responsable y que su ubicación corresponda a su pestaña existente en el entorno esperado. Reutiliza esa pestaña; no dupliques agentes ni abras otra instancia del orquestador. Envía la tarea y comprueba la respuesta o que el agente está trabajando antes de avanzar:

```powershell
hc send "<TERMINAL_AGENTE>" "<TAREA>"
```

Si Herdr está disponible pero no existe esa terminal viva válida, aplica el ajuste `herdr`: si está activo, abre una pestaña nueva para el agente responsable en el espacio activo; si está inactivo, bloquea la delegación e informa el motivo al llamador. No uses una sesión aislada o task/subagent alternativo para sortear un bloqueo cuando Herdr está disponible. Si Herdr está confirmado como no disponible, delega por el método alternativo de la plataforma al agente del rol definido para la fase.

Consulta los comandos y sus argumentos con `herdr-app commands` cuando sea necesario antes de usar `herdr-app do`.

Al recibir «Despierta al equipo», usa el espacio activo reportado por `herdr-app status` como destino de todas las pestañas. No ejecutes `space.new`: si no hay un espacio activo utilizable, informa el bloqueo al orquestador. Arranca cada pestaña en la carpeta raíz de la fábrica (`<factory-root>`), no en `path` del proyecto activo. Solo crea o reutiliza pestañas dentro del espacio activo. Respeta el flag `herdr`: si está inactivo, no crees pestañas nuevas aunque se haya solicitado preparar el equipo; informa qué agentes no pudieron prepararse.

## 2. Apertura del espacio y las pestañas por agente

Abre pestañas nuevas solo si `settings.json` tiene `herdr: true`. Si está en `false`, no abras pestañas nuevas; reutiliza pestañas válidas existentes o informa el bloqueo según corresponda. Cuando esté permitido abrirlas, abre solo los agentes de la fase en curso. Cada agente tiene su propia pestaña, aunque varios participen en la misma fase. Avanza a la siguiente fase cuando la anterior haya producido su resultado esperado.

### Preparar todo el equipo y dejarlo en espera

Si el usuario pide despertar a todos los agentes antes de asignar o aclarar una especificación, puedes abrir o reutilizar una pestaña para cada agente único de la [tabla de agentes](../README.md#agentes) solo si `herdr` está activo. Si no está activo, no abras pestañas nuevas; conserva las existentes y comunica cualquier bloqueo. El orquestador permanece en su pestaña principal; no abras otra instancia.

Envía a cada agente que admita mensajes una instrucción explícita de espera, por ejemplo:

```text
El equipo está preparado en espera. No inicies tu fase, no redactes ni supongas una especificación, y no crees planes, tareas, pruebas ni cambios. Espera a que el usuario asigne y aclare la especificación y a que el orquestador te indique explícitamente tu fase. Se mantienen todas las compuertas SDLC/TDD y aprobaciones.
```

Esta preparación solo deja los agentes disponibles; no inicia requisitos, planificación ni ninguna otra fase. No inventes una especificación. Cuando el usuario asigne y aclare una, continúa con la apertura y ejecución normal por fases, respetando todas las compuertas.

En PowerShell, usa pares `--argumento valor` para `herdr-app do`. Pasa `--argv` y `--props` como JSON entre comillas simples; duplica las barras invertidas de las rutas dentro del JSON. Escribe los booleanos como `false` sin comillas y los IDs como cadenas.

En «Despierta al equipo», toma el ID del espacio activo de `herdr-app status` y usa la raíz de la fábrica como carpeta de inicio. Crea allí una pestaña para cada agente que falte:

```powershell
$factoryRoot = 'C:\ruta\a\la\fábrica'
$activeSpaceId = '<ID_ESPACIO_ACTIVO>'
$agentArgv = '["copilot","--agent","analista-requisitos","--autopilot","--yolo","--name","analista-requisitos"]'
herdr-app do tab.new --space $activeSpaceId --name "analista-requisitos" --folder $factoryRoot --argv $agentArgv --focus false
```

Para iniciar otro agente, crea otra pestaña con el nombre de ese agente; no lo añadas como panel de un agente existente:

```powershell
$architectArgv = '["copilot","--agent","arquitecto","--autopilot","--yolo","--name","arquitecto"]'
herdr-app do tab.new --space $activeSpaceId --name "arquitecto" --folder $factoryRoot --argv $architectArgv --focus false
```

`pane.split` no se usa para iniciar agentes. Puede dividir un panel para mostrar un mod en un panel contiguo. Este ejemplo usa `file-explorer`, instalado en esta máquina y sin propiedades adicionales:

```powershell
herdr-app do pane.split --direction right --pane "<ID_PANEL>" --mod "file-explorer"
```

Si el mod requiere propiedades, pásalas como objeto JSON con `--props`; sus claves dependen del mod:

```powershell
herdr-app do pane.split --direction right --pane "<ID_PANEL>" --mod "<MOD_INSTALADO>" --props '{"file":"C:\\ruta\\archivo.md"}'
```

El `--pane` omitido usa el panel enfocado. Obtén los IDs reales con `herdr-app ls`; no los inventes ni reutilices de otra sesión. Comprueba con `hc read --lines 50 "<TERMINAL_AGENTE>"` que el agente arrancó en la carpeta raíz de la fábrica. Si no es así, repórtalo al orquestador y no continúes.

## 3. Parámetros de inicio

Usa en `--argv` el nombre exacto del agente indicado en la [tabla del README](../README.md#agentes), tanto para `--agent` como para `--name`. `--autopilot --yolo` no sustituye la confirmación explícita del usuario para commits, push y PR. No abras otra instancia del orquestador.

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
- Que remita bloqueos y solicitudes de permiso al orquestador con `hc send "<TERMINAL_ORQUESTADOR>"`. `documentador-codigo` no ejecuta comandos: deja esos mensajes en su informe y el llamador los recoge con `hc read`.

Para esperar a que termine el turno actual del agente y luego leer su salida:

```powershell
hc wait "<TERMINAL_AGENTE>"
hc read --lines 50 "<TERMINAL_AGENTE>"
```

También se puede combinar el envío con la espera usando `hc send --wait "<TERMINAL_AGENTE>" '<TEXTO>'`. `hc wait --children all` espera a que terminen los agentes auxiliares propios; `hc wait --children any` devuelve la siguiente novedad o mensaje. No uses `wait` para comprobar que un programa acaba de arrancar: primero inspecciona su pantalla con `hc read`.


## Bloqueo sin especificación aclarada

Antes de ejecutar cualquier fase posterior a la 3, comprueba que existe en `<factory-root>\.specs\` una carpeta `<NNN-nombre>\` con la especificación aclarada y aprobada, sin preguntas abiertas.

Si no existe, tiene preguntas abiertas o no está aprobada, no ejecutes fases posteriores a la aclaración. En el flujo normal, abre solo la pestaña `analista-requisitos` para levantar o aclarar requisitos; el orquestador informa las preguntas al usuario y espera su respuesta y aprobación. No asumas respuestas.

Si el usuario pidió preparar todo el equipo, puedes abrir o conservar también las demás pestañas, pero deja todos los agentes en espera con la instrucción anterior. No asignes trabajo ni permitas que comiencen planificación o fases posteriores por estar ya abiertos.

## 5. Verificación final

1. `herdr-app status`: `errors` vacío.
2. `herdr-app ls`: cada agente de las fases abiertas tiene su propia pestaña, con el nombre del agente y sin duplicados.
3. `hc ls --table`: cada agente aparece en su pestaña (`<espacio> / <pestaña>`) con estado vivo, sin errores.
4. `hc read --lines 50 "<TERMINAL_AGENTE>"`: el agente muestra la instrucción inicial recibida.
5. Si el nombre de una pestaña no coincide exactamente con el nombre del agente en la [tabla de agentes](../README.md#agentes), repórtalo al orquestador. No lo renombres sin confirmación.

Al terminar, anota qué agentes están listos y cuáles están bloqueados.

No cierres terminales (`hc kill`, `tab.close`) para «reiniciar» un agente sin confirmación del usuario.

## 6. Cierre del equipo

Solo cuando el usuario haya pedido **expresamente** cerrar el equipo.

1. Identifica en vivo qué cerrar (los IDs son temporales, no reutilices los de sesiones anteriores):

   ```powershell
   herdr-app ls
   hc ls --table
   ```

   Selecciona únicamente las pestañas del equipo del proyecto, según la [tabla de agentes](../README.md#agentes).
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
