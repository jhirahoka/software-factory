# Despertar el equipo de un proyecto en Herdr

Guía operativa única para elegir el canal de delegación, preparar, verificar y cerrar el equipo. El [orquestador](../.agents/orquestador.agent.md) y el [README](../README.md) remiten aquí sin duplicar el procedimiento.

Los marcadores `<...>` se sustituyen por valores de la sesión actual.

## Antes de empezar

- Usa los roles de la [tabla de agentes](../README.md#agentes). No dupliques agentes ni abras otra instancia del orquestador.
- La carpeta del proyecto (`path` en `projects.json`, relativa a la fábrica) debe existir. Su registro exige Git local según [Proyectos registrados](../README.md#proyectos-registrados). No copies definiciones de agentes al proyecto.
- Conserva alcance, fases, compuertas SDLC/TDD y aprobaciones, independientemente del canal de delegación.

## 1. Inspección antes de delegar

Lee `settings.json` antes de cada delegación y decide el canal:

| Configuración y estado | Acción |
|---|---|
| `herdr.enabled: false` | Delega al rol responsable mediante agentes de la sesión (task/subagent), sin abrir pestañas ni inspeccionar Herdr. Su disponibilidad no bloquea esta delegación. |
| `herdr.enabled: true`, Herdr disponible | Usa siempre pestañas: `hc send` a la terminal del responsable, que lleva el nombre del rol. Si no está viva, prepárala según la sección 2. |
| `herdr.enabled: true`, Herdr no disponible, inspección fallida o estado ambiguo | Informa el bloqueo; no delegues con agentes de la sesión. |

Con `herdr.enabled: true`, inspecciona en este orden:

```powershell
herdr-app status     # estado real de la instancia/sesión y errores
herdr-app ls         # espacios, pestañas y terminales
hc ls --table        # agentes vivos, ubicación y estado
```

Decide la disponibilidad por `herdr-app status`, no por tener los comandos instalados. Que falte la pestaña o terminal de un rol no es un bloqueo: prepárala.

Valida con `hc ls --table` que el responsable esté vivo en la pestaña y entorno esperados. Dirígete a cada agente por el nombre de su rol. Los IDs de espacios, pestañas, paneles y terminales son **temporales**: obtén los actuales, no los inventes ni reutilices de otra sesión. Consulta `herdr-app commands` si necesitas confirmar argumentos de `herdr-app do`.

Por cualquier canal, comprueba la respuesta o el estado de trabajo antes de avanzar y recoge resultados, bloqueos y permisos por ese mismo canal.

## 2. Apertura del espacio y las pestañas por agente

Con `herdr.enabled: false`, prepara al equipo mediante agentes de la sesión, sin depender de pestañas existentes. Los comandos Herdr siguientes solo aplican al flujo `herdr.enabled: true` disponible.

En el flujo normal, prepara solo a los responsables de la fase actual; avanza cuando la anterior produzca el resultado esperado. En Herdr, cada agente tiene su propia pestaña, aunque compartan fase.

### Preparar todo el equipo y dejarlo en espera

Si el usuario pide «Despierta al equipo» antes de asignar o aclarar una especificación, prepara cada agente único de la tabla del README por el canal configurado. No inicies ninguna fase ni inventes una especificación. Envía a cada agente que admita mensajes:

```text
El equipo está preparado en espera. No inicies tu fase, no redactes ni supongas una especificación, y no crees planes, tareas, pruebas ni cambios. Espera a que el usuario asigne y aclare la especificación y a que el orquestador te indique explícitamente tu fase. Se mantienen todas las compuertas SDLC/TDD y aprobaciones.
```

Con Herdr, abre las pestañas con [`despertar_equipo.py`](../scripts/despertar_equipo.py), indicando los roles que necesites (sin roles, todo el equipo):

```powershell
python <factory-root>\scripts\despertar_equipo.py analista-requisitos
```

El script usa el espacio activo, crea una pestaña por rol con una terminal de ese nombre, arranca la CLI y el modelo configurados para el rol ([`herdr.defaults` y `herdr.roles`](../README.md#configuración-de-la-fábrica)) en `<factory-root>` (no en `path` del proyecto) y reutiliza las terminales vivas. No envía tareas ni inicia fases. Si informa un error, comunícalo al orquestador; no crees la pestaña a mano. El orquestador permanece en su pestaña principal.

No uses `pane.split` para iniciar agentes: solo para mostrar un mod instalado en un panel contiguo, por ejemplo `file-explorer` (instalado en esta máquina, sin propiedades adicionales). En PowerShell, usa pares `--argumento valor` y pasa `--props` como JSON entre comillas simples, con barras invertidas duplicadas en rutas, booleanos sin comillas e IDs como cadenas:

```powershell
herdr-app do pane.split --direction right --pane "<ID_PANEL>" --mod "file-explorer"
herdr-app do pane.split --direction right --pane "<ID_PANEL>" --mod "<MOD_INSTALADO>" --props '{"file":"C:\\ruta\\archivo.md"}'
```

Las claves de `--props` dependen del mod; omitir `--pane` usa el panel enfocado. Obtén los IDs con `herdr-app ls`. Comprueba con `hc read --lines 50 <rol>` que el agente arrancó en la raíz de la fábrica; de lo contrario, informa al orquestador y no continúes.

## 3. Parámetros de inicio

El script arranca cada agente según su `cli`, y añade `--model <modelo>` si el rol lo define:

| `cli` | Comando |
|---|---|
| `copilot` | `copilot --agent <rol> --autopilot --yolo --name <rol>`, con `FACTORY_ROL=<rol>` en el entorno |
| `claude` | `claude --agent <rol> --permission-mode auto --name <rol>` |

Copilot no comunica a los hooks el rol de `--agent`; `FACTORY_ROL` permite aplicar el límite por rol. Un Copilot abierto a mano con `--agent` no lo tiene.

Con `--permission-mode auto`, Claude Code puede pedir confirmación en su pestaña: revísala con `hc read`. Ningún modo sustituye las confirmaciones explícitas del usuario para commits, push y PR de [Flujos Git](../.skills/flujos-git/references/confirmaciones.md).

Una terminal viva que se reutiliza conserva la CLI y el modelo con que arrancó; los cambios de `settings.json` aplican a las pestañas nuevas.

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
hc read --lines 50 <rol>
hc send <rol> "<INSTRUCCIONES_INICIALES>"
```

`hc send` pega el texto y pulsa Enter. El agente remite bloqueos y permisos al orquestador con `hc send "<TERMINAL_ORQUESTADOR>" "<MENSAJE>"`. Excepción: `documentador-codigo` no ejecuta comandos; deja los mensajes en su informe y el llamador los recoge con `hc read`.

Para esperar el fin del turno y leer la salida:

```powershell
hc wait <rol>
hc read --lines 50 <rol>
```

| Variante | Uso |
|---|---|
| `hc send --wait <rol> "<TEXTO>"` | Enviar y esperar |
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
| `hc ls --table` | Cada agente vivo, sin errores y en su ubicación esperada (`<espacio> / <pestaña>`) |
| `hc read --lines 50 <rol>` | Instrucción inicial recibida |

Si un nombre de pestaña no coincide con la tabla del README, informa al orquestador; no lo renombres sin confirmación. Tampoco cierres terminales (`hc kill`, `tab.close`) para reiniciar agentes sin confirmación del usuario.

## 6. Cierre del equipo

Solo cierra el equipo cuando el usuario lo pida **expresamente**. Con agentes de sesión, gestiona el cierre por ese canal; los comandos siguientes solo aplican a Herdr.

1. Identifica en vivo las pestañas del equipo del proyecto con `herdr-app ls` y `hc ls --table`, según la tabla de agentes.
2. Si hay agentes trabajando, trabajo pendiente u origen dudoso de pestañas o terminales, **no interrumpas ni cierres**. Resuelve el alcance con el usuario o comunica el bloqueo al llamador (al orquestador, con `hc send`).
3. Cierra las pestañas seleccionadas una a una:

   ```powershell
   herdr-app do tab.close --id "<ID_PESTAÑA>" --confirmed true
   ```

   Esto finaliza todos los terminales de la pestaña, incluidos los de sus paneles.
4. Verifica con `herdr-app ls` y `hc ls --table` que el equipo ya no aparece y el resto sigue intacto.

No cierres la sesión principal del orquestador, pestañas o procesos ajenos, Herdr ni el espacio completo.
