# Software Factory

Flujo de desarrollo basado en **SDLC** (ciclo de vida del desarrollo de software) con **TDD** (desarrollo guiado por pruebas): las pruebas unitarias se escriben antes de implementar, y la implementación avanza hasta que pasen.

## Requisitos y herramientas

Herramientas que usa el flujo de la fábrica:

| Herramienta | Propósito | Documentación |
|---|---|---|
| **Spec Kit** (indicado como «speckit») | Desarrollo basado en especificaciones: requisitos, planes y tareas. Las especificaciones se guardan en `<factory-root>\.specs\` (ver [Flujo SDLC con TDD](#flujo-sdlc-con-tdd)). | [Guía de Spec Kit](artefactos/spec-kit.md) |
| **graphify** | Genera el grafo de conocimiento del repositorio en `graphify-out\` (`GRAPH_REPORT.md`, `graph.html`, `graph.json`). Esa carpeta no se versiona (`/graphify-out/` en `.gitignore`). | [Guía de graphify](artefactos/graphify.md) |

Para instalar Spec Kit (CLI `specify`), consulta la [guía de instalación](artefactos/spec-kit.md). La ubicación de las especificaciones y su flujo se describen en [Flujo SDLC con TDD](#flujo-sdlc-con-tdd).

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
| 8. Implementación | Escribir el código según las tareas hasta que las pruebas pasen (`desarrollador-angular`), con cambios mínimos y enfocados. Después, en este orden: 1º documentar el código y la arquitectura de los módulos afectados (`documentador-codigo`); 2º actualizar el README y las guías de uso afectadas (`documentador`). Ambos pasos ocurren antes de la fase 9 y de la fase 10. |
| 9. Revisión | Validar el resultado, revisar código y pruebas, corregir hallazgos y obtener aprobación. |
| 10. Despliegue | Desplegar el cambio, con plan de reversión y verificación posterior. |
| 11. Mantenimiento | Monitorear, corregir errores y mejorar. Actualizar la documentación afectada: la de código por `documentador-codigo` y la operativa por `devops`. `documentador` no interviene en esta fase. |

Cada requerimiento se almacena en su propia carpeta numerada dentro de `.specs\` en la raíz de la fábrica, por ejemplo `<factory-root>\.specs\001-nombre\`. La carpeta debe contener:

- `spec.md`: requisitos, alcance e criterios de aceptación.
- `plan.md`: arquitectura, diseño y decisiones técnicas.
- `tasks.md`: tareas ordenadas, dependencias y criterios de verificación.
- `evidencias\`: resultados verificables generados por las fases completadas.

`analista-requisitos` redacta y guarda `spec.md`; `arquitecto` guarda `plan.md` y `tasks.md`, y verifica su coherencia con `spec.md`. El resto de agentes conserva estas tres entradas y aporta a `evidencias\` únicamente una evidencia nueva de su fase, como resultados de pruebas, comprobaciones, revisión o despliegue. No modifica una evidencia existente ni crea ni modifica archivos de evidencia fuera de la subcarpeta correspondiente al requisito.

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

El agente `orquestador` solo se invoca mediante solicitud explícita del usuario. Sin esa solicitud, la tarea se delega directamente al subagente apropiado; no se atribuye al `orquestador` una coordinación que no fue activada.

| Agente | Fases | Rol |
|---|---|---|
| `orquestador` | 1–11 | Coordina el flujo y delega cada fase al agente responsable; si no está disponible, informa el bloqueo en lugar de asumir su rol. |
| `analista-requisitos` | 1–3 | Levanta requisitos, redacta la especificación y plantea preguntas de aclaración. |
| `arquitecto` | 4–6 | Diseña el plan, divide tareas y verifica la coherencia entre especificación, plan y tareas. |
| `desarrollador-angular` | 8 | Implementa funcionalidades en Angular hasta que las pruebas pasen; no escribe documentación técnica del código. |
| `documentador-codigo` | 8, 11 | Documenta el código con JSDoc/TSDoc, añade comentarios solo para lógica no obvia y mantiene la documentación de arquitectura, módulos y ejemplos de uso. En `.ts` solo añade o edita comentarios; nunca cambia la lógica ni el código. |
| `pruebas-unitarias` | 7 | Escribe primero las pruebas unitarias enfocadas del comportamiento esperado. |
| `qa` | 9 | Valida el resultado contra los criterios de aceptación y reporta fallos. |
| `revisor` | 9 | Hace revisión de código y de seguridad, y aprueba o rechaza. |
| `devops` | 10–11 | Administra Git (ramas, commits, push y PRs), despliega, define la reversión, monitorea y mantiene la documentación operativa. |
| `documentador` | 8 | Mantiene el README, la documentación general y las guías de uso del proyecto; actúa después de `documentador-codigo` y antes de QA y devops. Enlaza la documentación de código de `documentador-codigo` sin copiarla. |

### Modelos de los agentes

Todos los agentes configurados en `.github\agents\` usan `model: Auto`:

| Agente | Modelo |
|---|---|
| `orquestador` | `Auto` |
| `analista-requisitos` | `Auto` |
| `arquitecto` | `Auto` |
| `pruebas-unitarias` | `Auto` |
| `desarrollador-angular` | `Auto` |
| `qa` | `Auto` |
| `revisor` | `Auto` |
| `devops` | `Auto` |
| `documentador` | `Auto` |
| `documentador-codigo` | `Auto` |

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
| `documentador-codigo` | `read`, `search`, `shell`, `edit` |

Para `revisor`, `shell` no proporciona aislamiento de solo lectura; sigue sujeto a las reglas existentes de solo lectura.

### Reparto de la documentación

Para evitar duplicidades, cada tipo de documentación tiene un único responsable; ningún agente copia el contenido de otro, sino que lo enlaza:

| Documentación | Responsable |
|---|---|
| Especificaciones en `.specs\` | `analista-requisitos` |
| JSDoc/TSDoc del código, comentarios de lógica no obvia, arquitectura y módulos, ejemplos de código | `documentador-codigo` |
| `README.md`, documentación general del proyecto y guías de uso | `documentador` |
| Guías operativas, despliegue y Git | `devops` |

Durante el mantenimiento (fase 11), la documentación se reparte así: `documentador-codigo` actualiza la documentación de código afectada por los cambios y `devops` actualiza la documentación operativa. `documentador` solo trabaja en la fase 8.

El `desarrollador-angular` no escribe documentación técnica del código. Los documentos de arquitectura siguen los [Principios de desarrollo](#principios-de-desarrollo).

En archivos `.ts`, `documentador-codigo` solo puede añadir o editar comentarios JSDoc/TSDoc y comentarios de lógica no obvia. Nunca cambia la lógica ni el código.

## Ejecución de agentes en Herdr

El orquestador gestiona la ejecución de agentes en Herdr; las reglas operativas están en [orquestador.agent.md](.github/agents/orquestador.agent.md).

Abre o reutiliza una pestaña independiente para cada agente y nómbrala con el identificador de ese agente. No coloques varios agentes en la misma pestaña ni dupliques un agente.

Si el usuario pide despertar todo el equipo sin una especificación asignada y aclarada, se pueden abrir o reutilizar las pestañas de todos los agentes y dejarlos en espera; el orquestador conserva su pestaña principal. Esto solo prepara el equipo: no inicia requisitos ni fases, no autoriza planificar y no permite inventar una especificación. Las compuertas del flujo SDLC/TDD y las aprobaciones siguen vigentes. Consulta la [guía de Herdr](artefactos/herdr-equipo.md) para las instrucciones de espera.

| Fase | Agente | Pestaña |
|---|---|---|
| `1-3 Requisitos y especificación` | `analista-requisitos` | `analista-requisitos` |
| `4-6 Plan y coherencia` | `arquitecto` | `arquitecto` |
| `7 Pruebas unitarias` | `pruebas-unitarias` | `pruebas-unitarias` |
| `8 Implementación` | `desarrollador-angular` | `desarrollador-angular` |
| `8 Implementación` | `documentador-codigo` | `documentador-codigo` |
| `8 Implementación` | `documentador` | `documentador` |
| `9 Revisión` | `qa` | `qa` |
| `9 Revisión` | `revisor` | `revisor` |
| `10 Despliegue y mantenimiento` | `devops` | `devops` |
| `11 Mantenimiento` | `documentador-codigo` | `documentador-codigo` |

En la fase 11, reutiliza la pestaña de `documentador-codigo` abierta en la fase 8; si aún no existe, abre esa pestaña.

Para los pasos de uso (inspección, apertura por fases, argv, instrucciones iniciales y verificación), consulta [Despertar el equipo de un proyecto en Herdr](artefactos/herdr-equipo.md).

## Proyectos registrados

La lista de proyectos registrados está en `projects.json`, en la raíz de la fábrica. Al registrar un proyecto, usa `templates/project.json` como plantilla y completa sus campos: `name`, `description`, `technologies`, `path` y `repository`. Cada proyecto registrado es un objeto con esa estructura. Los proyectos no necesitan contener agentes; no copies las definiciones de agentes de la fábrica a los proyectos.

Al registrar un proyecto sin repositorio local, pregunta si se desea crear uno; si acepta, pregunta si será solo local o también remoto en GitHub. La ausencia de remoto no significa que falte el repositorio local: no reinicialices ni cambies repositorios existentes sin autorización. Para uno nuevo, `devops` prepara Gitflow con `main` y `develop` locales, dejando `develop` activa; si es necesario, puede hacer un commit inicial vacío solo con autorización conforme a [Control de versiones](#control-de-versiones). Si hay archivos, nunca los incluyas sin autorización específica.

Para crear el remoto en GitHub, solicita y confirma propietario, nombre y visibilidad. Las confirmaciones de commit y push son separadas y obligatorias: respectivamente, archivos exactos y mensaje; remoto, rama y commits, según [Control de versiones](#control-de-versiones). Si el usuario rechaza algún paso o este falla, informa el resultado y el estado real, sin fingir éxito. El campo `repository` debe reflejar la realidad: no inventes una URL; déjalo vacío si no existe un remoto.

El registro no altera las reglas de `spec.md`, `plan.md`, `tasks.md` y `evidencias\` descritas en [Flujo SDLC con TDD](#flujo-sdlc-con-tdd).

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