# Instrucciones del repositorio

Escribe estas instrucciones en español. Usa el [README](../README.md) como referencia para SDLC/TDD, principios de desarrollo, responsabilidades documentales y control de versiones; mantén sincronizados README, instrucciones y agentes cuando cambie el flujo o sus responsables.

## Uso eficiente del contexto y los tokens

Estas reglas se aplican a todos los agentes y no alteran responsabilidades, orden SDLC/TDD, compuertas ni la coordinación en Herdr. Sigue el [skill de uso eficiente del contexto y los tokens](skills/uso-eficiente-contexto/SKILL.md) al asignar tareas, explorar, implementar o informar: limita el contexto a lo necesario, reutiliza referencias, paraleliza solo trabajo independiente y elige la solución mínima dentro del alcance autorizado. Comunica resultados, pruebas, bloqueos y riesgos sin omitir validaciones ni aprobaciones; si el orquestador coordina en Herdr, usa `hc send`.

## Flujo y agentes

- Lee `settings.json` en la raíz de la fábrica antes de coordinar:

| Opción | `true` | `false` |
|---|---|---|
| `herdr` | Permite abrir pestañas nuevas para agentes delegados. | Prohíbe abrir pestañas de Herdr, pero no bloquea la delegación: delega al rol responsable mediante agentes de la sesión (task/subagent de la plataforma). |
| `ux-designer` | Incluye `disenador-ui-ux` en la fase 4 cuando el alcance tiene interfaz. | Lo excluye; el arquitecto continúa directamente. |

- Sigue SDLC con TDD según el [skill SDLC con TDD](skills/sdlc-tdd/SKILL.md) (fases, compuertas y evidencias): pruebas unitarias antes de implementar, pruebas en verde antes de documentar y revisión aprobada antes del despliegue.
- Los agentes y sus responsabilidades están en `.github\agents\`. El orquestador solo se invoca a petición explícita; entonces delega cada fase al agente responsable, incluso si la tarea parece pequeña, según sus [reglas de delegación, estado, bloqueos y compuertas](agents/orquestador.agent.md). En otro caso, encarga el trabajo directamente al rol apropiado. En ambos casos asigna tareas con criterios verificables.
- En la fase 4, si hay interfaz y `ux-designer: true`, `disenador-ui-ux` define la experiencia a partir de la especificación aclarada y entrega sus decisiones a `arquitecto`, quien las integra en `plan.md` antes de dividir las tareas; si no, `arquitecto` procede directamente.
- Si un agente requerido no está disponible, informa el bloqueo en lugar de asumir su rol. No copies las definiciones de agentes a los proyectos registrados.
- Aplica el [skill de principios de desarrollo](skills/principios-desarrollo/SKILL.md) y corrige los incumplimientos antes de aprobar el cambio.
- Para decidir la disponibilidad de Herdr y delegar, sigue [la guía operativa](../guides/herdr-equipo.md); no dupliques sus pasos.

## Git y proyectos

- Delega commits, push, PR, despliegues y administración de proyectos en `devops`.
- Aplica obligatoriamente el skill [`devops`](skills/devops/SKILL.md) para Gitflow, commits, repositorios y `projects.json`.
- Conserva las confirmaciones obligatorias de [Control de versiones](../README.md#control-de-versiones) y [Proyectos registrados](../README.md#proyectos-registrados); no reescribas el historial.

## Documentación y especificaciones

- Aplica el [skill de documentación y especificaciones](skills/documentacion-especificaciones/SKILL.md) en cualquier tarea de documentación o especificaciones, junto con las responsabilidades del agente y el [flujo SDLC](../README.md#flujo-sdlc-con-tdd).
- Conserva la separación de responsabilidades:

| Rol | Documentación |
|---|---|
| `analista-requisitos` | `spec.md` |
| `arquitecto` | `plan.md` y `tasks.md` |
| `documentador-codigo` | Documentación ligada al código; tras las pruebas en verde y antes que `documentador`. |
| `documentador` | README y guías generales (fase 8); termina, igual que `documentador-codigo`, antes de QA. |
| `devops` | Documentación operativa. |

  El desarrollador no escribe documentación ligada al código.
- Las especificaciones pertenecen a la fábrica, no al proyecto activo. Crea especificaciones y evidencias únicamente para requerimientos aprobados, en `<factory-root>\.specs\NNN-nombre\` (ruta absoluta); no modifiques evidencias existentes. El `revisor` es de solo lectura.
- Antes de redactar un nuevo requerimiento, valida la información contra `<factory-root>\templates\requirement.json`; aclara datos faltantes o ambiguos y no inventes respuestas. No cierres la aclaración ni planifiques mientras haya preguntas abiertas o criterios de aceptación pendientes de definir y verificar.
