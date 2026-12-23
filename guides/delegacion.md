# Delegación a los agentes

Reglas de delegación que valen con `herdr.enabled` en true o en false. Lo propio de las pestañas de Herdr está en la [guía de Herdr](herdr-equipo.md).

## Antes de delegar

- Usa los roles de la [tabla de agentes](../README.md#agentes) que no estén [desactivados](../README.md#roles-desactivados). No dupliques agentes ni abras otra instancia del orquestador.
- Identifica el proyecto de la petición según [Proyecto de cada petición](../.agents/skills/gestion-proyectos/references/registro.md#proyecto-de-cada-petición); si no es único, pregunta antes de delegar.
- La carpeta del proyecto (`path` en `projects.json`, relativa a la fábrica) debe existir. Su registro exige Git local según [Proyectos registrados](../README.md#proyectos-registrados). No copies definiciones de agentes al proyecto.
- Conserva alcance, fases, [compuertas SDLC/TDD](../.agents/skills/sdlc-tdd/SKILL.md#compuertas) y aprobaciones, independientemente del canal de delegación.

## Elección del canal

Lee `settings.json` antes de cada delegación y decide el canal:

| Configuración y estado | Acción |
|---|---|
| `herdr.enabled: false` | Delega al rol responsable mediante agentes de la sesión (task/subagent), sin abrir pestañas ni inspeccionar Herdr. Su disponibilidad no bloquea esta delegación. |
| `herdr.enabled: true`, Herdr disponible | Usa siempre pestañas: `hc send` a la terminal del responsable, que lleva el nombre del rol. Si no está viva, prepárala según la [guía de Herdr](herdr-equipo.md#2-apertura-de-las-pestañas). |
| `herdr.enabled: true`, Herdr no disponible, inspección fallida o estado ambiguo | Informa el bloqueo; no delegues con agentes de la sesión. |

Por cualquier canal, comprueba la respuesta o el estado de trabajo antes de avanzar y recoge resultados, bloqueos y permisos por ese mismo canal.

## Instrucciones iniciales

Por cualquier canal, la instrucción inicial debe indicar:

| Dato | Regla |
|---|---|
| Responsable y contexto | Agente, proyecto identificado (`name` y `path`) y fase asignada; trabajar solo en esa fase |
| Especificación | Ruta absoluta de la carpeta de la especificación aclarada ([artefactos y evidencias](../.agents/skills/documentacion-especificaciones/references/artefactos-evidencias.md)), nunca relativa al proyecto |
| Escritura de especificaciones | Solo en la carpeta `.specs` de la fábrica, nunca en el proyecto |
| Levantamiento sin especificación | Solo si se asignó explícitamente a `analista-requisitos`: consultar al usuario y plantear preguntas, sin inventar requisitos |
| Informe | Devolver al llamador, por el canal de delegación, el resultado, el bloqueo o el permiso pendiente, en breve; si es largo, en un archivo y su ruta |

## Trabajo en paralelo

Delega a la vez solo lo que no dependa de un resultado pendiente: `qa` y `revisor` en la fase 9, o requerimientos distintos que no toquen los mismos archivos. Las compuertas SDLC/TDD y los relevos (`disenador-ui-ux` → `arquitecto`, `documentador-codigo` → `documentador`) van en serie.

El orquestador delega en los demás agentes de la fábrica. Para agilizar su tarea, cada agente puede además repartirla entre varios agentes en paralelo, con estas condiciones:

- Solo partes independientes de su propia fase; nunca la fase de otro rol.
- Los ayudantes son de su mismo rol (así rigen sus límites) o de exploración en solo lectura.
- Dos ayudantes no editan el mismo archivo.
- Quien delega integra, verifica el conjunto y entrega una sola evidencia.
- El canal sigue la [tabla de elección](#elección-del-canal); con Herdr, los ayudantes de sesión son solo de exploración.

## Espera y cierre del equipo

- Preparar agentes y dejarlos en espera no autoriza ejecutar fases ni inventar una especificación: rigen las [compuertas](../.agents/skills/sdlc-tdd/SKILL.md#compuertas).
- Comunica qué agentes están listos o bloqueados.
- Solo cierra el equipo cuando el usuario lo pida **expresamente**. Con agentes de sesión, gestiona el cierre por ese canal; con Herdr, según su [cierre del equipo](herdr-equipo.md#5-cierre-del-equipo).
