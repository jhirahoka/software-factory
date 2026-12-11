# Despertar el equipo de un proyecto en Herdr

Guía operativa única para elegir el canal de delegación, preparar, verificar y cerrar el equipo. El [orquestador](../.agents/orquestador.agent.md) y el [README](../README.md) remiten aquí sin duplicar el procedimiento.

Los marcadores `<...>` se sustituyen por valores de la sesión actual.

## Antes de empezar

- Usa los roles de la [tabla de agentes].../README.md#agentes). No dupliques agentes ni abras otra instancia del orquestador.
- La carpeta del proyecto .`path` en `projects.json`, relativa a la fábrica) debe existir. Su registro exige Git local según [Proyectos registrados].../README.md#proyectos-registrados). No copies definiciones de agentes al proyecto.
- Conserva alcance, fases, compuertas SDLC/TDD y aprobaciones, independientemente del canal de delegación.

## 1. Inspección antes de delegar

Lee `settings.json` antes de cada delegación y decide el canal:

| Configuración y estado | Acción |
|---|---|
| `herdr: false` | Delega al rol responsable mediante agentes de la sesión .task/subagent), sin abrir pestañas ni inspeccionar Herdr. Su disponibilidad no bloquea esta delegación. |
| `herdr: true`, Herdr disponible | Usa exclusivamente `hc send` a la terminal viva del responsable. Reutiliza su pestaña válida; si falta, prepárala en el espacio activo según la sección 2. |
| `herdr: true`, Herdr explícitamente no disponible | Delega al mismo rol mediante el método alternativo de la plataforma. |
| `herdr: true`, inspección fallida o estado ambiguo | Informa el bloqueo; no uses el método alternativo. |

Con `herdr: true`, inspecciona en este orden:

```powershell
herdr-app status     # estado real de la instancia/sesión y errores
herdr-app ls         # espacios, pestañas y terminales
hc ls --table        # agentes vivos, ubicación y estado
```

Decide la disponibilidad por `herdr-app status`, no por tener los comandos instalados:

| Estado observado | Interpretación |
|---|---|
| Aplicación/instancia en ejecución | Disponible, aunque aún no haya espacio o pestaña utilizable |
| Estado explícito de aplicación detenida o sin conexión | No disponible |
| Falta de espacio o terminal válida con la aplicación disponible | No demuestra indisponibilidad; prepara la pestaña si es posible o informa el bloqueo, sin habilitar task/subagent alternativo |
| Comandos no ejecutables, inspección fallida o estado ambiguo | Bloqueo de inspección; no demuestra indisponibilidad |

Valida con `hc ls --table` que el responsable esté vivo en la pestaña y entorno esperados. Los IDs de espacios, pestañas, paneles y terminales son **temporales**: obtén los actuales, no los inventes ni reutilices de otra sesión. Consulta `herdr-app commands` si necesitas confirmar argumentos de `herdr-app do`.

Por cualquier canal, comprueba la respuesta o el estado de trabajo antes de avanzar y recoge resultados, bloqueos y permisos por ese mismo canal.

## 2. Apertura del espacio y las pestañas por agente

Con `herdr: false`, prepara al equipo mediante agentes de la sesión, sin depender de pestañas existentes. Los comandos Herdr siguientes solo aplican al flujo `herdr: true` disponible.

En el flujo normal, prepara solo a los responsables de la fase actual; avanza cuando la anterior produzca el resultado esperado. En Herdr, cada agente tiene su propia pestaña, aunque compartan fase.

### Preparar todo el equipo y dejarlo en espera

Si el usuario pide «Despierta al equipo» antes de asignar o aclarar una especificación, prepara cada agente único de la tabla del README por el canal configurado. No inicies ninguna fase ni inventes una especificación. Envía a cada agente que admita mensajes:

```text
El equipo está preparado en espera. No inicies tu fase, no redactes ni supongas una especificación, y no crees planes, tareas, pruebas ni cambios. Espera a que el usuario asigne y aclare la especificación y a que el orquestador te indique explícitamente tu fase. Se mantienen todas las compuertas SDLC/TDD y aprobaciones.
```

Con Herdr, usa exclusivamente el espacio activo de `herdr-app status`; no ejecutes `space.new`. Sin espacio activo utilizable, informa el bloqueo al orquestador. Crea o reutiliza allí las pestañas y arráncalas en `<factory-root>`, no en `path` del proyecto. El orquestador permanece en su pestaña principal.

En PowerShell, usa pares `--argumento valor`. Pasa `--props` como JSON entre comillas simples, con barras invertidas duplicadas en rutas, booleanos sin comillas e IDs como cadenas. En este equipo, `copilot` es un script `.ps1`: `--argv` no lo inicia y deja la pestaña en PowerShell. Crea la pestaña sin `--argv` y arranca Copilot enviando el comando a su terminal:

```powershell
$factoryRoot = 'C:\ruta\a\la\fábrica'
$activeSpaceId = '<ID_ESPACIO_ACTIVO>'
$agentName = 'analista-requisitos'
herdr-app do tab.new --space $activeSpaceId --name $agentName --folder $factoryRoot --focus false
herdr-app ls # Obtén el ID de la terminal recién creada
hc send "<TERMINAL_AGENTE>" "copilot --agent analista-requisitos --autopilot --yolo --name analista-requisitos"
```

Repite para cada agente que falte, sustituyendo su nombre en `--name` y en las opciones `--agent` y `--name` del comando enviado con `hc send`. No uses `pane.split` para iniciar agentes: solo para mostrar un mod instalado en un panel contiguo, por ejemplo `file-explorer` .instalado en esta máquina, sin propiedades adicionales):

```powershell
herdr-app do pane.split --direction right --pane "<ID_PANEL>" --mod "file-explorer"
herdr-app do pane.split --direction right --pane "<ID_PANEL>" --mod "<MOD_INSTALADO>" --props '{"file":"C:\\ruta\\archivo.md"}'
```

Las claves de `--props` dependen del mod; omitir `--pane` usa el panel enfocado. Obtén los IDs con `herdr-app ls`. Comprueba con `hc read --lines 50 "<TERMINAL_AGENTE>"` que el agente arrancó en la raíz de la fábrica; de lo contrario, informa al orquestador y no continúes.

## 3. Parámetros de inicio

En el comando enviado con `hc send`, usa el nombre exacto de la tabla del README para `--agent` y `--name`. `--autopilot --yolo` no sustituye las confirmaciones explícitas del usuario para commits, push y PR de [Flujos Git](../.skills/flujos-git/SKILL.md#confirmaciones-obligatorias).

## 4. Instrucciones iniciales con `hc send`

Por cualquier canal, la instrucción inicial debe indicar:

| Dato | Regla |
|---|---|
| Responsable y contexto | Agente, proyecto y fase asignada; trabajar solo en esa fase |
| Especificación | Ruta absoluta `<factory-root>\.specs\<nombre-proyecto>\<NNN-nombre-requerimiento>\` de la especificación aclarada, nunca relativa al proyecto |
| Escritura de especificaciones | Solo en `<factory-root>\.specs\`, nunca en el proyecto |
| Levantamiento sin especificación | Solo si se asignó explícitamente a `analista-requisitos`: consultar al usuario y plantear preguntas, sin inventar requisitos |
| Bloqueos y permisos | Devolverlos al llamador por el canal de delegación |

En Herdr, comprueba primero con `hc read` que el programa esté listo; después envía las instrucciones completas:

```powershell
hc read --lines 50 "<TERMINAL_AGENTE>"
hc send "<TERMINAL_AGENTE>" "<INSTRUCCIONES_INICIALES>"
```

`hc send` pega el texto y pulsa Enter. El agente remite bloqueos y permisos al orquestador con `hc send "<TERMINAL_ORQUESTADOR>" "<MENSAJE>"`. Excepción: `documentador-codigo` no ejecuta comandos; deja los mensajes en su informe y el llamador los recoge con `hc read`.

Para esperar el fin del turno y leer la salida:

```powershell
hc wait "<TERMINAL_AGENTE>"
hc read --lines 50 "<TERMINAL_AGENTE>"
```

| Variante | Uso |
|---|---|
| `hc send --wait "<TERMINAL_AGENTE>" "<TEXTO>"` | Enviar y esperar |
| `hc wait --children all` | Esperar a todos los agentes auxiliares propios |
| `hc wait --children any` | Recibir la siguiente novedad o mensaje |

No uses `wait` para comprobar el arranque: inspecciona primero la pantalla con `hc read`.

## Bloqueo sin especificación aclarada

Antes de ejecutar fases posteriores a la 3, exige una carpeta `<factory-root>\.specs\<nombre-proyecto>\<NNN-nombre-requerimiento>\` con especificación aclarada y aprobada, sin preguntas abiertas.

Si falta alguna condición, delega solo a `analista-requisitos` para levantar o aclarar requisitos por el canal configurado. El orquestador comunica las preguntas al usuario y espera respuestas y aprobación; no las asumas ni avances a planificación.

Si el usuario pidió preparar todo el equipo, los demás agentes pueden quedar disponibles, pero permanecen en espera hasta su asignación y el cumplimiento de las compuertas.

## 5. Verificación final

Por cualquier canal, verifica la recepción de instrucciones y comunica qué agentes están listos o bloqueados. En Herdr, comprueba además:

| Comando | Resultado requerido |
|---|---|
| `herdr-app status` | `errors` vacío |
| `herdr-app ls` | Una pestaña por agente de las fases abiertas, con su nombre exacto y sin duplicados |
| `hc ls --table` | Cada agente vivo, sin errores y en su ubicación esperada .`<espacio> / <pestaña>`) |
| `hc read --lines 50 "<TERMINAL_AGENTE>"` | Instrucción inicial recibida |

Si un nombre de pestaña no coincide con la tabla del README, informa al orquestador; no lo renombres sin confirmación. Tampoco cierres terminales .`hc kill`, `tab.close`) para reiniciar agentes sin confirmación del usuario.

## 6. Cierre del equipo

Solo cierra el equipo cuando el usuario lo pida **expresamente**. Con agentes de sesión, gestiona el cierre por ese canal; los comandos siguientes solo aplican a Herdr.

1. Identifica en vivo las pestañas del equipo del proyecto con `herdr-app ls` y `hc ls --table`, según la tabla de agentes.
2. Si hay agentes trabajando, trabajo pendiente u origen dudoso de pestañas o terminales, **no interrumpas ni cierres**. Resuelve el alcance con el usuario o comunica el bloqueo al llamador .al orquestador, con `hc send`).
3. Cierra las pestañas seleccionadas una a una:

   ```powershell
   herdr-app do tab.close --id "<ID_PESTAÑA>" --confirmed true
   ```

   Esto finaliza todos los terminales de la pestaña, incluidos los de sus paneles.
4. Verifica con `herdr-app ls` y `hc ls --table` que el equipo ya no aparece y el resto sigue intacto.

No cierres la sesión principal del orquestador, pestañas o procesos ajenos, Herdr ni el espacio completo.
