# AGENTS.md

Escribe estas instrucciones en español. Usa el [README](README.md) como referencia para SDLC/TDD, principios de desarrollo, responsabilidades documentales y control de versiones; mantén sincronizados README, instrucciones y agentes cuando cambie el flujo o sus responsables.

## Uso eficiente del contexto y los tokens

Estas reglas se aplican a todos los agentes y no alteran responsabilidades, orden SDLC/TDD, compuertas ni la coordinación en Herdr. Sigue el [skill de uso eficiente del contexto y los tokens](.agents/skills/uso-eficiente-contexto/SKILL.md) al asignar tareas, explorar, implementar o informar: limita el contexto a lo necesario, reutiliza referencias, paraleliza solo trabajo independiente y elige la solución mínima dentro del alcance autorizado. Comunica resultados, pruebas, bloqueos y riesgos sin omitir validaciones ni aprobaciones; si el orquestador coordina en Herdr, usa `hc send`.

## Flujo y agentes

- Lee `settings.json` en la raíz de la fábrica antes de coordinar; el efecto de `herdr.enabled` y `roles` está en [Configuración de la fábrica](README.md#configuración-de-la-fábrica). Con `herdr.enabled: false` la delegación no se bloquea: se usan agentes de la sesión.
- Sigue SDLC con TDD según el [skill SDLC con TDD](.agents/skills/sdlc-tdd/SKILL.md) (fases, compuertas y evidencias); las que dependen de un rol siguen los [roles desactivados](README.md#roles-desactivados).
- Los agentes y sus responsabilidades están en [`.agents/`](.agents/). El orquestador solo se invoca a petición explícita; entonces delega cada fase al agente responsable, salvo el [trabajo directo](#trabajo-directo), según sus [reglas de delegación, estado, bloqueos y compuertas](.agents/orquestador.agent.md). En otro caso, encarga el trabajo al rol apropiado, con la misma salvedad. En ambos casos asigna tareas con criterios verificables.
- Los skills portables están en [`.agents/skills/`](.agents/skills/); cada agente carga únicamente los skills necesarios para su tarea.
- Actualiza primero las fuentes de `.agents/`. Los adaptadores de plataforma deben regenerarse desde ellas sin enlaces simbólicos.
- Fase 4: `disenador-ui-ux` entrega sus decisiones a `arquitecto`, quien las integra en `plan.md` antes de dividir las tareas; las condiciones están en el [flujo SDLC](README.md#flujo-sdlc-con-tdd).
- Si un agente requerido no está disponible, informa el bloqueo en lugar de asumir su rol. Un [rol desactivado](README.md#roles-desactivados) no cuenta como no disponible: aplica a su fase lo que indica esa tabla. No copies las definiciones de agentes a los proyectos registrados.
- Aplica el [skill de principios de desarrollo](.agents/skills/principios-desarrollo/SKILL.md) y corrige los incumplimientos antes de aprobar el cambio.
- Para decidir la disponibilidad de Herdr y delegar, sigue [delegación](guides/delegacion.md) y, con Herdr, [su guía operativa](guides/herdr-equipo.md); no dupliques sus pasos. Todo agente puede repartir su tarea en paralelo según [Trabajo en paralelo](guides/delegacion.md#trabajo-en-paralelo).
- Evita crear shells en segundo plano siempre que sea posible: ejecuta los comandos en primer plano.
- Cuando haya que preguntar al usuario, usa siempre `ask user` (la herramienta AskUserQuestion); nunca preguntes en texto plano. Los agentes delegados no preguntan directamente: informan la pregunta a quien los llamó, que la plantea con `ask user`. Cada pregunta declara su tipo de aviso: `Aprobar` (una compuerta: especificación, plan o resultado), `Confirmar` (una operación que exige confirmación: commit, push, PR, despliegue, cambio de versión o alta de proyecto) o `Aclarar` (cualquier otra). En Claude Code el tipo es el `header` de la pregunta (si la llamada lleva varias, cuenta el de la primera); en Copilot CLI, que no tiene ese campo, la pregunta empieza por el tipo y dos puntos.

### Memoria

La memoria de la fábrica está en [`.memory/memory.md`](.memory/memory.md): léela al empezar y actualízala con lo que convenga recordar (preferencias del usuario y referencias). No dupliques ahí lo que ya dicen estas instrucciones; si una regla es de la fábrica, va aquí. Es la única memoria: no guardes recuerdos en la memoria propia de cada CLI.

### Trabajo directo

La sesión principal y el orquestador pueden hacer sin delegar, con o sin Herdr:

- Commit, push y PR.
- Ediciones pequeñas de documentación, configuración o listas de pendientes como `TODO.md` (no `tasks.md`).
- Cambios pequeños de código, con sus pruebas y su documentación: como máximo 2 archivos de código (sin contar los de pruebas) y unas 30 líneas, con criterios claros y sin decisiones de diseño, dependencias ni cambios de API o de modelo de datos. Si hay dudas o el cambio crece, delega.

Siempre se delegan requisitos, especificación y plan, revisión (`revisor`), QA (`qa`), despliegues, administración de proyectos y el trabajo largo o paralelo, salvo que el rol esté [desactivado](README.md#roles-desactivados).

El trabajo directo conserva las [compuertas](.agents/skills/sdlc-tdd/SKILL.md#compuertas), confirmaciones, artefactos y principios de desarrollo; en un requerimiento, la evidencia `evidencias/pruebas-unitarias*.md`; y todo cambio de código lo aprueba `revisor` antes del commit o del despliegue (además, `qa` si pertenece a un requerimiento). Estas exigencias solo aplican con el rol [activo](README.md#roles-desactivados). No cubre la falta de un agente requerido.

## Git y proyectos

- Identifica el proyecto de cada petición según [Proyecto de cada petición](.agents/skills/gestion-proyectos/references/registro.md#proyecto-de-cada-petición) antes de escribir archivos, delegar u operar.
- Delega despliegues y administración de proyectos en `devops`. Commits, push y PR admiten [trabajo directo](#trabajo-directo); si los delegas, van a `devops`.
- Al encargar a `devops` que prepare un commit, no le prohíbas escribir archivos: crear el reporte de coste del requerimiento es parte de ese paso.
- Aplica obligatoriamente [`flujos-git`](.agents/skills/flujos-git/SKILL.md), [`gestion-proyectos`](.agents/skills/gestion-proyectos/SKILL.md) y [`despliegue-mantenimiento`](.agents/skills/despliegue-mantenimiento/SKILL.md) según la operación.
- Conserva las confirmaciones obligatorias de [Control de versiones](README.md#control-de-versiones) y [Proyectos registrados](README.md#proyectos-registrados); no reescribas el historial.

## Documentación y especificaciones

- Aplica el [skill de documentación y especificaciones](.agents/skills/documentacion-especificaciones/SKILL.md) en cualquier tarea de documentación o especificaciones, junto con las responsabilidades del agente y el [flujo SDLC](README.md#flujo-sdlc-con-tdd).
- Conserva el [reparto de la documentación](README.md#reparto-de-la-documentación). `documentador-codigo` actúa tras las pruebas en verde y antes que `documentador`; ambos terminan antes de QA. El desarrollador no escribe documentación ligada al código.
- Las especificaciones pertenecen a la fábrica, no al proyecto; su ubicación y las [evidencias](.agents/skills/documentacion-especificaciones/references/artefactos-evidencias.md) se rigen por ese documento. Crea especificaciones y evidencias únicamente para requerimientos aprobados; la excepción es el [borrador](.agents/skills/documentacion-especificaciones/references/artefactos-evidencias.md#borrador). El `revisor` es de solo lectura.
- Antes de redactar un nuevo requerimiento, valida la información contra `<factory-root>\templates\requirement.json`; aclara datos faltantes o ambiguos y no inventes respuestas. No cierres la aclaración ni planifiques mientras haya preguntas abiertas o criterios de aceptación pendientes de definir y verificar.
