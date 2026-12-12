# Despertar el equipo de un proyecto en Herdr

Guía operativa única para elegir el canal de delegación, preparar, verificar y cerrar el equipo. El [orquestador](../.agents/orquestador.agent.md) y el [README](../README.md) remiten aquí sin duplicar el procedimiento.

Los marcadores `<...>` se sustituyen por valores de la sesión actual.

## Antes de empezar

- Usa los roles de la [tabla de agentes](../README.md#agentes) que no estén [desactivados](../README.md#roles-desactivados). No dupliques agentes ni abras otra instancia del orquestador.
- La carpeta del proyecto (`path` en `projects.json`, relativa a la fábrica) debe existir. Su registro exige Git local según [Proyectos registrados](../README.md#proyectos-registrados). No copies definiciones de agentes al proyecto.
- Conserva alcance, fases, compuertas SDLC/TDD y aprobaciones, independientemente del canal de delegación.

## 1. Inspección antes de delegar

Lee `settings.json` antes de cada delegación y decide el canal:

| Configuración y estado | Acción |
|---|---|
| `herdr.enabled: false` | Delega al rol responsable mediante agentes de la sesión (task/subagent), sin abrir pestañas ni inspeccionar Herdr. Su disponibilidad no bloquea esta delegación. |
| `herdr.enabled: true`, Herdr disponible | Usa siempre pestañas: `hc send` a la terminal del responsable, que lleva el nombre del rol. Si no está viva, prepárala según la sección 2. |
| `herdr.enabled: true`, Herdr no disponible, inspección fallida o estado ambiguo | Informa el bloqueo; no delegues con agentes de la sesión. |

Por cualquier canal, comprueba la respuesta o el estado de trabajo antes de avanzar y recoge resultados, bloqueos y permisos por ese mismo canal. El resto de la guía solo aplica a Herdr, salvo lo que diga otra cosa.

Con Herdr, inspecciona:

```powershell
herdr-app status     # disponibilidad real y errores
hc ls --table        # agentes vivos, ubicación y estado
```

Decide la disponibilidad por `herdr-app status`, no por tener los comandos instalados. Que falte la terminal de un rol no es un bloqueo: prepárala. Dirígete a cada agente por el nombre de su rol. Los IDs de Herdr son **temporales**: obtén los actuales, no los inventes ni reutilices de otra sesión.

## 2. Apertura de las pestañas

Prepara solo a los responsables de la fase actual; avanza cuando la anterior produzca el resultado esperado. Abre las pestañas con [`despertar_equipo.py`](../scripts/despertar_equipo.py), indicando los roles (sin roles, todo el equipo):

```powershell
python "<factory-root>\scripts\despertar_equipo.py" analista-requisitos
```

El script crea en el espacio activo una pestaña por rol con una terminal de ese nombre, arranca la CLI configurada ([`herdr.defaults` y `herdr.roles`](../README.md#configuración-de-la-fábrica)), con el modelo de su adaptador, en `<factory-root>` (no en `path` del proyecto) y reutiliza las terminales vivas. No envía tareas ni inicia fases. Si informa un error, comunícalo al orquestador; no crees la pestaña a mano ni uses `pane.split` para iniciar agentes.

- Copilot no comunica a los hooks el rol de `--agent`; el script pasa `FACTORY_ROL` para aplicar el límite por rol. Un Copilot abierto a mano no lo tiene.
- Claude Code arranca con `--permission-mode auto` y puede pedir confirmación en su pestaña. Ningún modo sustituye las confirmaciones explícitas del usuario para commits, push y PR de [Flujos Git](../.agents/skills/flujos-git/references/confirmaciones.md).
- Una terminal reutilizada conserva la CLI y el modelo con que arrancó.

### Preparar todo el equipo y dejarlo en espera

Si el usuario pide «Despierta al equipo» antes de asignar o aclarar una especificación, prepara cada agente activo de la tabla del README por el canal configurado. No inicies ninguna fase ni inventes una especificación. Envía a cada agente que admita mensajes:

```text
El equipo está preparado en espera. No inicies tu fase, no redactes ni supongas una especificación, y no crees planes, tareas, pruebas ni cambios. Espera a que el usuario asigne y aclare la especificación y a que el orquestador te indique explícitamente tu fase. Se mantienen todas las compuertas SDLC/TDD y aprobaciones.
```

## 3. Instrucciones iniciales

Por cualquier canal, la instrucción inicial debe indicar:

| Dato | Regla |
|---|---|
| Responsable y contexto | Agente, proyecto y fase asignada; trabajar solo en esa fase |
| Especificación | Ruta absoluta `<factory-root>\.specs\<nombre-proyecto>\<NNN-nombre-requerimiento>\` de la especificación aclarada, nunca relativa al proyecto |
| Escritura de especificaciones | Solo en `<factory-root>\.specs\`, nunca en el proyecto |
| Levantamiento sin especificación | Solo si se asignó explícitamente a `analista-requisitos`: consultar al usuario y plantear preguntas, sin inventar requisitos |
| Informe | Devolver al llamador, por el canal de delegación, el resultado, el bloqueo o el permiso pendiente, en breve; si es largo, en un archivo y su ruta |

## 4. Enviar y esperar

```powershell
hc wait <rol>                                    # recién abierto: espera a que esté listo
hc send --wait <rol> "<INSTRUCCIONES_INICIALES>" # envía y espera el fin del turno
```

- Todo `hc send` a `arquitecto` o `desarrollador-angular`, incluidos los de seguimiento, lleva en el propio mensaje (no en una variable) la carpeta `.specs/...`; si no, lo bloquea la [compuerta de delegación](../README.md#hooks). Envía el mensaje de espera tal cual, sin añadidos.
- El agente informa con `hc send` a quien le envió el encargo: la dirección del atributo `from` de la etiqueta `<hc from="…">`. No escribas otra dirección en el encargo. Excepción: `documentador-codigo` no ejecuta comandos; deja el informe en su pantalla.
- Un solo `wait` por llamada de herramienta, sin `sleep` ni bucles: los informes llegan al terminar la llamada. Que venza el plazo (180 s) no es un fallo; vuelve a esperar.
- No sondees con `hc read`. Úsalo (`hc read --lines 50 <rol>`) solo si el estado es `blocked`, `error` o terminado (Herdr avisa solo en tus agentes), si el envío falla o devuelve `not_started`, o para recoger el informe de `documentador-codigo`. No reenvíes sin leer: el texto pudo llegar.

### Trabajo en paralelo

Delega a la vez solo lo que no dependa de un resultado pendiente: `qa` y `revisor` en la fase 9, o requerimientos distintos que no toquen los mismos archivos. Las compuertas SDLC/TDD y los relevos (`disenador-ui-ux` → `arquitecto`, `documentador-codigo` → `documentador`) van en serie. Hay una terminal por rol: un rol no trabaja en paralelo consigo mismo.

Envía a todos sin `--wait` y después usa `hc wait --children any` o `all`. Para agentes que no abriste tú, `hc wait <rol>`.

### Reutilizar un agente vivo

- Antes de enviarle un encargo, mira su estado en `hc ls --table`. Si está `working`, espera; si está `blocked` o `error`, léelo.
- Envíale el encargo directamente: conserva su contexto. Si es de otro requerimiento, indica en las [instrucciones iniciales](#3-instrucciones-iniciales) que sustituye al anterior.
- No limpies su contexto con `/clear` ni `/new`: en Copilot abren una sesión sin el rol. Si necesita empezar de cero, pide confirmación para cerrar su pestaña (como en la [sección 6](#6-cierre-del-equipo)) y reábrela con el script.

## Bloqueo sin especificación aclarada

Antes de ejecutar fases posteriores a la 3, exige una carpeta `<factory-root>\.specs\<nombre-proyecto>\<NNN-nombre-requerimiento>\` con especificación aclarada y aprobada, sin preguntas abiertas.

Si falta alguna condición, delega solo a `analista-requisitos` para levantar o aclarar requisitos. El orquestador comunica las preguntas al usuario y espera respuestas y aprobación; no las asumas ni avances a planificación. Un equipo preparado en espera sigue en espera hasta su asignación y el cumplimiento de las compuertas.

## 5. Verificación final

Comunica qué agentes están listos o bloqueados. En Herdr, `herdr-app status` debe tener `errors` vacío y `hc ls --table`, cada agente vivo, sin errores, sin duplicados y en la pestaña con su nombre exacto. Si un nombre no coincide, informa al orquestador; no lo renombres ni cierres terminales (`hc kill`, `tab.close`) para reiniciar agentes sin confirmación del usuario.

## 6. Cierre del equipo

Solo cierra el equipo cuando el usuario lo pida **expresamente**. Con agentes de sesión, gestiona el cierre por ese canal.

1. Identifica en vivo las pestañas del equipo del proyecto con `herdr-app ls` y `hc ls --table`, según la tabla de agentes.
2. Si hay agentes trabajando, trabajo pendiente u origen dudoso de pestañas o terminales, **no interrumpas ni cierres**. Resuelve el alcance con el usuario o comunica el bloqueo al llamador.
3. Cierra las pestañas seleccionadas una a una; finaliza todas las terminales de cada una:

   ```powershell
   herdr-app do tab.close --id "<ID_PESTAÑA>" --confirmed true
   ```

4. Verifica con `herdr-app ls` y `hc ls --table` que el equipo ya no aparece y el resto sigue intacto.

No cierres la sesión principal del orquestador, pestañas o procesos ajenos, Herdr ni el espacio completo.
