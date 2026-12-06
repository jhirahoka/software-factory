# Software Factory

Flujo de desarrollo basado en **SDLC** (ciclo de vida del desarrollo de software) con **TDD** (desarrollo guiado por pruebas): las pruebas unitarias se escriben antes de implementar, y la implementación avanza hasta que pasen.

## Requisitos y herramientas

Herramientas que usa el flujo de la fábrica:

| Herramienta | Propósito | Documentación |
|---|---|---|
| **Spec Kit** (indicado como «speckit») | Desarrollo basado en especificaciones: requisitos, planes y tareas. Las especificaciones se guardan en `<factory-root>\.specs\` (ver [Flujo SDLC con TDD](#flujo-sdlc-con-tdd)). | [Guía de Spec Kit](docs/guia-spec-kit.md) |
| **graphify** | Genera el grafo de conocimiento del repositorio en `graphify-out\` (`GRAPH_REPORT.md`, `graph.html`, `graph.json`). Esa carpeta no se versiona (`/graphify-out/` en `.gitignore`). | [Guía de graphify](docs/guia-graphify.md) |
| **agenttrail** | Panel local en vivo de `PLAN.md`. Genera o actualiza `AGENTS.md`, `CLAUDE.md`, `PLAN.md` y los hooks de `.claude\settings.local.json`. Requiere `npx` en la terminal. | [Guía rápida de agenttrail](docs/guia-agenttrail.md) |

Para instalar, inicializar y usar Spec Kit (CLI `specify` y comandos `/speckit-*`), consulta la [Guía de Spec Kit](docs/guia-spec-kit.md).

## Control de versiones

Se usan **Conventional Commits** y **Gitflow**:

- Commits: `<tipo>(<ámbito opcional>): <descripción>`, con el mensaje en inglés, por ejemplo `feat(auth): add login`. El título y el ámbito, si corresponde, se infieren de los diffs de los archivos que se incluirán. Tipos habituales: `feat`, `fix`, `docs`, `refactor`, `test`, `build`, `ci` y `chore`. Los cambios incompatibles se indican con `!` o `BREAKING CHANGE:` en el pie.
- `main` contiene las versiones publicadas; `develop` integra el trabajo para la próxima versión.
- `feature/<nombre>` parte de `develop` y se integra de vuelta en `develop`.
- `release/<versión>` parte de `develop` y se integra en `main` y `develop`.
- `hotfix/<nombre>` parte de `main` y se integra en `main` y `develop`.

Los commits, push y PR requieren solicitud y confirmación explícitas del usuario: para un commit, los archivos exactos y el mensaje; para un push, el remoto, la rama y los commits; para un PR, las ramas base y head, el título y la descripción. No se reescribe el historial.

## Principios de desarrollo

Todo el código del proyecto sigue estos principios:

- **Clean Architecture**: el dominio (reglas de negocio) no depende de la interfaz de usuario ni de la infraestructura; las dependencias apuntan hacia el dominio. En Angular, la lógica de negocio no vive en componentes ni plantillas, sino en servicios o casos de uso de la capa de dominio.
- **SOLID**: cada clase o módulo tiene una sola responsabilidad, se extiende sin modificar código existente, depende de abstracciones y tiene interfaces pequeñas y específicas.
- **KISS**: se elige la solución más simple que cumpla la especificación. No se añaden abstracciones, configuración ni funcionalidades anticipadas.
- **Clean Code**: nombres que revelan la intención, funciones pequeñas y con un solo propósito, sin código muerto ni comentarios que repitan lo que el código ya expresa, y errores tratados de forma explícita.

El `arquitecto` define los límites entre capas y las responsabilidades en el plan (fase 4); el `desarrollador-angular` los aplica (fase 8); el `pruebas-unitarias` los aplica también a las pruebas (fase 7); y el `revisor` verifica su cumplimiento (fase 9).

Si `documentador-codigo` detecta incumplimientos de estos principios al documentar el código (fase 8), el hallazgo vuelve al `desarrollador-angular` antes de QA y de la revisión. `documentador-codigo` no corrige el código ni acepta el incumplimiento.

## Flujo SDLC con TDD

| Fase | Responsabilidades |
|---|---|
| 1. Requisitos | Recopilar necesidades de stakeholders, priorizarlas y definir el alcance. |
| 2. Especificación | Describir qué y por qué, con historias de usuario y criterios de aceptación. |
| 3. Aclaración | Detectar y resolver ambigüedades y preguntas abiertas antes de planificar. |
| 4. Plan y diseño | Definir arquitectura (según [Principios de desarrollo](#principios-de-desarrollo)), tecnologías, modelos de datos e interfaces. |
| 5. Tareas | Dividir el plan en tareas pequeñas, ordenadas, con dependencias y verificables. |
| 6. Análisis de coherencia | Verificar que especificación, plan y tareas sean consistentes y sin huecos. |
| 7. Pruebas unitarias | Escribir primero las pruebas unitarias del comportamiento esperado (deben fallar). |
| 8. Implementación | Escribir el código según las tareas hasta que las pruebas pasen (`desarrollador-angular`), con cambios mínimos y enfocados. Después, en este orden: 1º documentar la API pública y la arquitectura de los módulos afectados (`documentador-codigo`); 2º actualizar el README y las guías de uso afectadas (`documentador`). Ambos pasos ocurren antes de la fase 9 y de la fase 10. |
| 9. Revisión | Validar el resultado, revisar código y pruebas, corregir hallazgos y obtener aprobación. |
| 10. Despliegue | Desplegar el cambio, con plan de reversión y verificación posterior. |
| 11. Mantenimiento | Monitorear, corregir errores y mejorar. Actualizar la documentación afectada: la de código por `documentador-codigo` y la operativa por `devops`. `documentador` no interviene en esta fase. |

Las especificaciones se almacenan en `.specs\` en la raíz de la fábrica, cada requerimiento en su propia carpeta con número de orden (p. ej. `.specs\001-nombre\`).

**Contexto de trabajo.** La fábrica es el contexto de orquestación. Su raíz (`<factory-root>`) es la carpeta de este repositorio, donde están `projects.json` y `.github\`. Los agentes pueden arrancar en la carpeta del proyecto activo: el código y los demás cambios pertenecen a ese proyecto. Las especificaciones pertenecen a la fábrica: su ubicación es siempre la ruta absoluta `<factory-root>\.specs\NNN-nombre\`, nunca una ruta relativa ni una carpeta dentro del proyecto activo. Antes de ejecutar comandos desde el proyecto, el orquestador comunica esa ruta absoluta al agente.

En la fase de aclaración, las preguntas abiertas o requisitos por aclarar de una especificación se consultan al usuario; no se asume ninguna respuesta. La aclaración no se cierra ni se avanza a planificación hasta que el usuario responda.

## Diagrama de flujo

```mermaid
flowchart TD
    A[Requisitos] --> B[Especificación]
    B --> C[Aclaración]
    C --> D[Plan y diseño]
    D --> E[Tareas]
    E --> F{Análisis de coherencia}
    F -- Inconsistente --> D
    F -- Coherente --> G[Pruebas unitarias]
    G --> H[Implementación]
    H --> I{Pruebas en verde?}
    I -- No --> H
    I -- Sí --> DC[Documentación de código]
    DC --> DG[Documentación general y guías]
    DG --> J[Revisión del resultado]
    J --> K{Aprobado?}
    K -- No --> H
    K -- Sí --> L[Despliegue]
    L --> M[Mantenimiento]
    M -. Nuevas necesidades .-> A
```

## Agentes

Definidos en `.github\agents\`.

| Agente | Fases | Rol |
|---|---|---|
| `orquestador` | 1–11 | Coordina el flujo y delega cada fase al agente responsable; si no está disponible, informa el bloqueo en lugar de asumir su rol. |
| `analista-requisitos` | 1–3 | Levanta requisitos, redacta la especificación y plantea preguntas de aclaración. |
| `arquitecto` | 4–6 | Diseña el plan, divide tareas y verifica la coherencia entre especificación, plan y tareas. |
| `desarrollador-angular` | 8 | Implementa funcionalidades en Angular hasta que las pruebas pasen; no escribe documentación técnica del código. |
| `documentador-codigo` | 8, 11 | Documenta la API pública con JSDoc/TSDoc, añade comentarios solo para lógica no obvia y mantiene la documentación de arquitectura, módulos y ejemplos de uso. En `.ts` solo añade o edita comentarios; nunca cambia la lógica ni el código. |
| `pruebas-unitarias` | 7 | Escribe primero las pruebas unitarias enfocadas del comportamiento esperado. |
| `qa` | 9 | Valida el resultado contra los criterios de aceptación y reporta fallos. |
| `revisor` | 9 | Hace revisión de código y de seguridad, y aprueba o rechaza. |
| `devops` | 10–11 | Administra Git (ramas, commits, push y PRs), despliega, define la reversión, monitorea y mantiene la documentación operativa. |
| `documentador` | 8 | Mantiene el README, la documentación general y las guías de uso del proyecto; actúa después de `documentador-codigo` y antes de QA y devops. Enlaza la documentación de código de `documentador-codigo` sin copiarla. |

### Modelos de los agentes

Estos son los modelos configurados en el frontmatter de cada agente:

| Agente | Modelo |
|---|---|
| `orquestador` | `Auto` |
| `analista-requisitos` | Claude Sonnet 5.5 (`claude-sonnet-5.5`) |
| `arquitecto` | Claude Opus 5.5 (`claude-opus-5.5`) |
| `pruebas-unitarias` | Claude Fable 5.2 (`claude-fable-5.2`) |
| `desarrollador-angular` | Claude Fable 5.2 (`claude-fable-5.2`) |
| `qa` | Claude Sonnet 5.5 (`claude-sonnet-5.5`) |
| `revisor` | Claude Opus 5.5 (`claude-opus-5.5`) |
| `devops` | Claude Sonnet 5.5 (`claude-sonnet-5.5`) |
| `documentador` | Claude Haiku 5.5 (`claude-haiku-5.5`) |
| `documentador-codigo` | Claude Sonnet 5.5 (`claude-sonnet-5.5`) |

Fable se asigna a las pruebas unitarias y a la implementación Angular por su enfoque en programación avanzada; Opus a arquitectura y revisión; Sonnet a requisitos, QA, DevOps y documentación ligada al código, que exige leer y verificar la API; y Haiku a la documentación general.

### Herramientas por agente

El orquestador no declara `tools` para conservar acceso a todas las herramientas, incluida la consulta al usuario y la coordinación en Herdr. Los demás agentes tienen estas herramientas explícitas:

| Agente | Herramientas |
|---|---|
| `orquestador` | Todas (sin campo `tools` en el frontmatter) |
| `analista-requisitos` | `read`, `search`, `shell`, `edit`, `web` |
| `arquitecto` | `read`, `search`, `shell`, `edit`, `web` |
| `pruebas-unitarias` | `read`, `search`, `shell`, `edit` |
| `desarrollador-angular` | `read`, `search`, `shell`, `edit`, `web` |
| `qa` | `read`, `search`, `shell`, `edit` |
| `revisor` | `read`, `search`, `shell`, `web` |
| `devops` | `read`, `search`, `shell`, `edit` |
| `documentador` | `read`, `search`, `shell`, `edit` |
| `documentador-codigo` | `read`, `search`, `edit` |

Para `revisor`, `shell` no proporciona aislamiento de solo lectura; sigue sujeto a las reglas existentes de solo lectura. `documentador-codigo` no tiene `shell`: no ejecuta comandos ni accede a Git, lo que impide commits, push, PR y despliegues. Tampoco envía mensajes con `hc send`; reporta sus pendientes, bloqueos y preguntas al agente llamador en su informe final.

### Reparto de la documentación

Para evitar duplicidades, cada tipo de documentación tiene un único responsable; ningún agente copia el contenido de otro, sino que lo enlaza:

| Documentación | Responsable |
|---|---|
| Especificaciones en `.specs\` | `analista-requisitos` |
| JSDoc/TSDoc de la API pública, comentarios de lógica no obvia, arquitectura y módulos, ejemplos de código | `documentador-codigo` |
| `README.md`, documentación general del proyecto y guías de uso | `documentador` |
| Guías operativas, despliegue y Git | `devops` |

Durante el mantenimiento (fase 11), la documentación se reparte así: `documentador-codigo` actualiza la documentación de código afectada por los cambios y `devops` actualiza la documentación operativa. `documentador` solo trabaja en la fase 8.

El `desarrollador-angular` no escribe documentación técnica del código. Los documentos de arquitectura siguen los [Principios de desarrollo](#principios-de-desarrollo).

En archivos `.ts`, `documentador-codigo` solo puede añadir o editar comentarios JSDoc/TSDoc y comentarios de lógica no obvia. Nunca cambia la lógica ni el código.

## Ejecución de agentes en Herdr

El orquestador gestiona la ejecución de agentes en Herdr; las reglas operativas están en [orquestador.agent.md](.github/agents/orquestador.agent.md).

| Pestaña | Agentes |
|---|---|
| `1-3 Requisitos y especificación` | `analista-requisitos` |
| `4-6 Plan y coherencia` | `arquitecto` |
| `7 Pruebas unitarias` | `pruebas-unitarias` |
| `8 Implementación` | `desarrollador-angular`, `documentador-codigo`, `documentador` |
| `9 Revisión` | `qa`, `revisor` |
| `10-11 Despliegue y mantenimiento` | `devops`, `documentador-codigo` (solo en la fase 11) |

En la fase 11, si el panel de `documentador-codigo` ya está abierto, se reutiliza; no se duplica el agente.

Para los pasos de uso (inspección, apertura por fases, argv, instrucciones iniciales y verificación), consulta [Despertar el equipo de un proyecto en Herdr](docs/guia-herdr-equipo.md).

Para arrancar y apagar agenttrail (inicialización, arranque diario, apagado y regeneración de `PLAN.md`), consulta [Guía rápida de agenttrail](docs/guia-agenttrail.md).

## Proyectos registrados

La lista de proyectos registrados está en `projects.json`, en la raíz de la fábrica. Al registrar un proyecto, usa `templates/project.json` como plantilla y completa sus campos: `name`, `description`, `technologies`, `path` y `repository`. Cada proyecto registrado es un objeto con esa estructura. Los proyectos no necesitan contener agentes; no copies las definiciones de agentes de la fábrica a los proyectos.

Para responder a «lista de proyectos registrados», lee `projects.json` y muestra los campos `name` y `path` de cada entrada. No uses como fuente `PLAN.md` ni otros documentos, que pueden estar desactualizados. No modifiques `projects.json` al responder.

## Flujo entre agentes

```mermaid
flowchart TD
    U([Usuario]) --> O[orquestador]
    O --> AR[analista-requisitos]
    AR -->|Especificación aclarada| AQ[arquitecto]
    AQ -->|Plan y tareas coherentes| PU[pruebas-unitarias]
    PU -->|Pruebas escritas| DA[desarrollador-angular]
    DA -->|Pruebas en verde| DK[documentador-codigo]
    DK -->|Incumplimientos| DA
    DK -->|Documentación de código lista| DC[documentador]
    DC -->|Documentación general lista| QA[qa]
    QA -->|Fallos| DA
    QA -->|Resultado validado| RV[revisor]
    RV -->|Rechazado| DA
    RV -->|Aprobado| DO[devops]
    DO --> O
    O --> U
```