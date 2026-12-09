# Instrucciones del repositorio

Escribe estas instrucciones en español. Usa el [README](../README.md) como referencia para SDLC/TDD, principios de desarrollo, responsabilidades documentales y control de versiones; mantén sincronizados README, instrucciones y agentes cuando cambie el flujo o sus responsables.

## Uso eficiente del contexto y los tokens

Estas reglas se aplican a todos los agentes. Sigue también el [skill de uso eficiente del contexto y los tokens](skills/uso-eficiente-contexto/SKILL.md) al asignar tareas, explorar, implementar o informar. Limita el contexto a lo necesario, reutiliza referencias, paraleliza solo trabajo independiente y elige la solución mínima dentro del alcance autorizado. Comunica resultados, pruebas, bloqueos y riesgos sin omitir validaciones ni aprobaciones; si el orquestador coordina en Herdr, usa `hc send`.

Estas reglas no alteran las responsabilidades, el orden SDLC/TDD, las compuertas ni la coordinación en Herdr.

## Flujo y agentes

- Lee `settings.json` en la raíz de la fábrica antes de coordinar. `herdr: true` permite abrir pestañas nuevas para agentes delegados; `herdr: false` prohíbe abrirlas. `ux-designer: true` incluye `disenador-ui-ux` cuando el alcance tiene interfaz; `false` lo excluye y el arquitecto continúa directamente.
- Sigue SDLC con TDD: pruebas unitarias antes de implementar, pruebas en verde antes de documentar y revisión aprobada antes del despliegue.
- Aplica el [skill SDLC con TDD](skills/sdlc-tdd/SKILL.md) para fases, compuertas y evidencias.
- Los agentes y sus responsabilidades están definidos en `.github\agents\`. El orquestador solo se invoca a petición explícita; cuando se invoque, delega cada fase al agente responsable, incluso si la tarea parece pequeña. En otro caso, encarga el trabajo directamente al rol apropiado.
- En la fase 4, si el alcance incluye una interfaz y `settings.json` tiene `ux-designer: true`, `disenador-ui-ux` define la experiencia a partir de la especificación aclarada y entrega sus decisiones a `arquitecto`, quien las integra en `plan.md` antes de dividir las tareas. Si el flag está inactivo o no hay interfaz, `arquitecto` procede directamente.
- Cuando coordine el orquestador, aplica sus [reglas de delegación, estado, bloqueos y compuertas](agents/orquestador.agent.md); asigna tareas con criterios verificables y paraleliza solo trabajo independiente. El README resume estas reglas sin duplicar el procedimiento.
- Si un agente requerido no está disponible, informa el bloqueo en lugar de asumir su rol. No copies las definiciones de agentes a los proyectos registrados.
- Aplica el [skill de principios de desarrollo](skills/principios-desarrollo/SKILL.md). Corrige los incumplimientos antes de aprobar el cambio.
- Para decidir la disponibilidad de Herdr y delegar, sigue el procedimiento único de [la guía operativa](../guides/herdr-equipo.md); no dupliques aquí sus pasos.

## Git y proyectos

- Delega commits, push, PR, despliegues y administración de proyectos en `devops`.
- Aplica obligatoriamente el skill [`devops`](skills/devops/SKILL.md) para Gitflow, commits, repositorios y `projects.json`.
- Conserva las confirmaciones obligatorias de [Control de versiones](../README.md#control-de-versiones) y [Proyectos registrados](../README.md#proyectos-registrados); no reescribas el historial.

## Documentación y especificaciones

- Para cualquier tarea de documentación o especificaciones, aplica obligatoriamente el [skill de documentación y especificaciones](skills/documentacion-especificaciones/SKILL.md), además de las responsabilidades del agente y el flujo SDLC descritos en el [README](../README.md#flujo-sdlc-con-tdd).
- Conserva la separación de responsabilidades: `analista-requisitos` redacta `spec.md`; `arquitecto`, `plan.md` y `tasks.md`; tras las pruebas en verde, `documentador-codigo` trabaja antes que `documentador` y ambos terminan antes de QA. El desarrollador no escribe documentación ligada al código; `documentador` mantiene README y guías generales en fase 8, y `devops`, la documentación operativa.
- Las especificaciones pertenecen a la fábrica, no al proyecto activo. Crea especificaciones y evidencias únicamente para requerimientos aprobados, en `<factory-root>\.specs\NNN-nombre\`, usando la ruta absoluta desde la raíz de la fábrica; no modifiques evidencias existentes. El `revisor` es de solo lectura.
- Antes de redactar un nuevo requerimiento, valida la información contra `<factory-root>\templates\requirement.json`; aclara datos faltantes o ambiguos y no inventes respuestas. No cierres la aclaración ni planifiques mientras haya preguntas abiertas o criterios de aceptación pendientes de definir y verificar.
