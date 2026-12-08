# Software Factory

Flujo de desarrollo basado en **SDLC** (ciclo de vida del desarrollo de software) con **TDD** (desarrollo guiado por pruebas): las pruebas unitarias se escriben antes de implementar, y la implementación avanza hasta que pasen.

## Requisitos y herramientas

Herramientas que usa el flujo de la fábrica:

| Herramienta | Propósito | Documentación |
|---|---|---|
| **Spec Kit** (indicado como «speckit») | Desarrollo basado en especificaciones: requisitos, planes y tareas. Las especificaciones se guardan en `<factory-root>\.specs\` (ver [Flujo SDLC con TDD](#flujo-sdlc-con-tdd)). | [Guía de Spec Kit](artefactos/spec-kit.md) |
| **graphify** | Genera el grafo de conocimiento del repositorio en `graphify-out\` (`GRAPH_REPORT.md`, `graph.html`, `graph.json`). Esa carpeta no se versiona (`/graphify-out/` en `.gitignore`). | [Guía de graphify](artefactos/graphify.md) |

## Control de versiones

Se usan **Conventional Commits** y **Gitflow**:

- Commits: `<tipo>(<ámbito opcional>): <descripción>`, con el mensaje en inglés, por ejemplo `feat(auth): add login`. El título y el ámbito, si corresponde, se infieren de los diffs de los archivos que se incluirán. Tipos habituales: `feat`, `fix`, `docs`, `refactor`, `test`, `build`, `ci` y `chore`. Los cambios incompatibles se indican con `!` o `BREAKING CHANGE:` en el pie.
- `main` contiene las versiones publicadas; `develop` integra el trabajo para la próxima versión.
- `feature/<nombre>` parte de `develop` y se integra de vuelta en `develop`.
- `release/<versión>` parte de `develop` y se integra en `main` y `develop`.
- `hotfix/<nombre>` parte de `main` y se integra en `main` y `develop`.

Los commits, push y PR requieren solicitud y confirmación explícitas del usuario: para un commit, los archivos exactos y el mensaje; para un push, el remoto, la rama y los commits; para un PR, las ramas base y head, el título y la descripción. La excepción es el commit inicial al crear un repositorio nuevo conforme a [Proyectos registrados](#proyectos-registrados): no requiere confirmación adicional y contiene únicamente `README.md`. No se reescribe el historial.

Al solicitar `commit <nombre del proyecto>`, busca primero el proyecto por `name` en `projects.json` y resuelve su `path` desde la raíz de la fábrica. El repositorio de trabajo debe ser el encontrado en esa ruta; no uses la fábrica ni `projects.json` como repositorio del commit. Antes de preparar el commit, verifica en la ruta del proyecto que existe un repositorio Git local y muestra su estado. Si no existe el proyecto o no contiene un repositorio Git local, informa el bloqueo y no actúes. Conserva las confirmaciones existentes: pide y confirma los archivos exactos y el mensaje Conventional Commit antes de ejecutar `git commit`.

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
| 4. Diseño y plan | Si el alcance incluye una interfaz, definir la experiencia de usuario —flujos, interacciones, estados, accesibilidad y dirección visual— (`disenador-ui-ux`); después, definir la arquitectura (según [Principios de desarrollo](#principios-de-desarrollo)), tecnologías, modelos de datos e interfaces (`arquitecto`), incorporando las decisiones UX relevantes en `plan.md`. Sin interfaz, el `arquitecto` procede directamente. |
| 5. Tareas | Dividir el plan en tareas pequeñas, ordenadas, con dependencias y verificables. |
| 6. Análisis de coherencia | Verificar que especificación, plan y tareas sean consistentes y sin huecos. |
| 7. Pruebas unitarias | Escribir primero las pruebas unitarias del comportamiento esperado (deben fallar). |
| 8. Implementación | Escribir el código según las tareas hasta que las pruebas pasen (`desarrollador-angular`), con cambios mínimos y enfocados. Después, en este orden: 1º documentar el código y la arquitectura de los módulos afectados (`documentador-codigo`); 2º actualizar el README y las guías de uso afectadas (`documentador`). Ambos pasos ocurren antes de la fase 9 y de la fase 10. |
| 9. Revisión | Validar el resultado, revisar código y pruebas, corregir hallazgos y obtener aprobación. |
| 10. Despliegue | Desplegar el cambio, con plan de reversión y verificación posterior. |
| 11. Mantenimiento | Monitorear, corregir errores y mejorar. Actualizar la documentación afectada: la de código por `documentador-codigo` y la operativa por `devops`. `documentador` no interviene en esta fase. |

Cada requerimiento se almacena en su propia carpeta numerada dentro de `.specs\` en la raíz de la fábrica, por ejemplo `<factory-root>\.specs\001-nombre\`. La carpeta debe contener:

- `spec.md`: requisitos, alcance y criterios de aceptación.
- `plan.md`: arquitectura, diseño y decisiones técnicas.
- `tasks.md`: tareas ordenadas, dependencias y criterios de verificación.
- `evidencias\`: resultados verificables generados por las fases completadas.

`analista-requisitos` redacta y guarda `spec.md`; cuando el alcance incluya una interfaz, `disenador-ui-ux` define la experiencia como insumo para el plan; `arquitecto` integra las decisiones UX relevantes, guarda `plan.md` y `tasks.md`, y verifica su coherencia con `spec.md`. Cada fase aporta a `evidencias\` únicamente una evidencia nueva, como resultados de pruebas, comprobaciones, revisión o despliegue. El `revisor` trabaja en solo lectura: comunica su decisión al llamador, quien encarga el registro de su evidencia a un agente con permiso de escritura. No se crean especificaciones ni evidencias sin un requerimiento aprobado; no se modifican evidencias existentes ni se crean o modifican fuera de la subcarpeta correspondiente al requisito.

**Contexto de trabajo.** La fábrica es el contexto de orquestación. Su raíz (`<factory-root>`) es la carpeta de este repositorio, donde están `projects.json` y `.github\`. Los agentes pueden arrancar en la carpeta del proyecto activo: el código y los demás cambios pertenecen a ese proyecto. Las especificaciones pertenecen a la fábrica: su ubicación es siempre la ruta absoluta `<factory-root>\.specs\NNN-nombre\`, nunca una ruta relativa ni una carpeta dentro del proyecto activo. Antes de ejecutar comandos desde el proyecto, el orquestador comunica esa ruta absoluta al agente.

Cuando el usuario solicita un nuevo requerimiento, valida la información proporcionada contra [la plantilla de requerimientos](templates/requirement.json): objetivo, alcance, criterios de aceptación y restricciones. El objetivo y el alcance incluido son el mínimo obligatorio y deben ser concretos y no vacíos. Consulta únicamente los datos faltantes o ambiguos y espera la respuesta; los criterios de aceptación, las restricciones y las exclusiones pueden quedar vacíos si el usuario confirma que aún están pendientes o que no aplican. Valida las respuestas antes de proceder, sin inventar datos ni considerar aprobado el requerimiento por estar completo.

En la fase de aclaración, las preguntas abiertas o requisitos por aclarar de una especificación se consultan al usuario; no se asume ninguna respuesta. La aclaración no se cierra ni se avanza a planificación hasta que el usuario responda. Los criterios de aceptación pendientes deben quedar definidos y ser verificables antes de cerrar esta fase.

Al coordinar, el orquestador delega por responsabilidad y encarga cada tarea con objetivo, alcance, contexto necesario y criterios verificables. Usa los artefactos del requerimiento aprobado como fuentes de estado, respeta las dependencias y compuertas, y devuelve los fallos al responsable sin inventar resultados. Solo paraleliza trabajo independiente; escala preguntas abiertas o autorizaciones pendientes y comunica una entrega breve con resultados, pruebas, bloqueos y riesgos. Las reglas de coordinación están en [.github/agents/orquestador.agent.md](.github/agents/orquestador.agent.md).

## Diagrama de flujo

```mermaid
flowchart TD
    A[Requisitos] --> B[Especificación]
    B --> C[Aclaración]
    C --> D[Diseño UX/UI y plan]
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
    K -- No --> R[Corrección por el responsable]
    R -->|Verificaciones necesarias| J
    K -- Sí --> L[Despliegue]
    L --> M[Mantenimiento]
    M -. Nuevas necesidades .-> A
```

## Agentes

Definidos en [`.github\agents\`](.github/agents/).

Todos los agentes aplican las [reglas compartidas de uso eficiente del contexto y los tokens](.github/copilot-instructions.md#uso-eficiente-del-contexto-y-los-tokens): contexto pertinente, referencias a artefactos, consultas acotadas y respuestas breves, sin omitir validaciones ni aprobaciones.

El agente `orquestador` solo se invoca mediante solicitud explícita del usuario. Sin esa solicitud, la tarea se delega directamente al subagente apropiado; no se atribuye al `orquestador` una coordinación que no fue activada.

| Agente | Fases | Rol |
|---|---|---|
| `orquestador` | 1–11 | Coordina el flujo y delega cada fase al agente responsable; si no está disponible, informa el bloqueo en lugar de asumir su rol. |
| `analista-requisitos` | 1–3 | Levanta requisitos, redacta la especificación y plantea preguntas de aclaración. |
| `disenador-ui-ux` | 4 | Define flujos, interacciones, estados, accesibilidad y dirección visual como insumo para el plan técnico. |
| `arquitecto` | 4–6 | Diseña el plan, divide tareas y verifica la coherencia entre especificación, plan y tareas. |
| `desarrollador-angular` | 8 | Implementa funcionalidades en Angular hasta que las pruebas pasen; no escribe documentación técnica del código. |
| `documentador-codigo` | 8, 11 | Documenta el código con JSDoc/TSDoc, añade comentarios solo para lógica no obvia y mantiene la documentación de arquitectura, módulos y ejemplos de uso. En `.ts` solo añade o edita comentarios; nunca cambia la lógica ni el código. |
| `pruebas-unitarias` | 7 | Escribe primero las pruebas unitarias enfocadas del comportamiento esperado. |
| `qa` | 9 | Valida el resultado contra los criterios de aceptación y reporta fallos. |
| `revisor` | 9 | Hace revisión de código y de seguridad, y aprueba o rechaza. |
| `devops` | 10–11 | Administra Git (ramas, commits, push y PRs), despliega, define la reversión, monitorea y mantiene la documentación operativa. |
| `documentador` | 8 | Mantiene el README, la documentación general y las guías de uso del proyecto; actúa después de `documentador-codigo` y antes de QA y devops. Enlaza la documentación de código de `documentador-codigo` sin copiarla. |

Los modelos y las herramientas se configuran en el frontmatter de cada agente en `.github\agents\`; ese frontmatter es la fuente de verdad y no se replica aquí. El `orquestador` omite `tools` para conservar acceso a todas las herramientas. En `revisor`, `shell` no proporciona aislamiento de solo lectura; sigue sujeto a las reglas existentes de solo lectura.

### Reparto de la documentación

Para evitar duplicidades, cada tipo de documentación tiene un único responsable; ningún agente copia el contenido de otro, sino que lo enlaza:

| Documentación | Responsable |
|---|---|
| Especificaciones en `.specs\` | `analista-requisitos` |
| JSDoc/TSDoc del código, comentarios de lógica no obvia, arquitectura y módulos, ejemplos de código | `documentador-codigo` |
| `README.md`, documentación general del proyecto y guías de uso | `documentador` |
| Guías operativas, despliegue y Git | `devops` |

Las fases y los límites de cada responsable figuran en la [tabla de agentes](#agentes); los documentos de arquitectura siguen los [Principios de desarrollo](#principios-de-desarrollo).

## Ejecución de agentes en Herdr

El orquestador gestiona la ejecución de agentes en Herdr conforme a [sus reglas](.github/agents/orquestador.agent.md). La disponibilidad de Herdr determina el canal de delegación; aplica el procedimiento único de [Despertar el equipo de un proyecto en Herdr](artefactos/herdr-equipo.md), que también establece cómo preparar agentes en espera.

## Proyectos registrados

La lista de proyectos registrados está en `projects.json`, en la raíz de la fábrica. Al registrar un proyecto, usa `templates/project.json` como plantilla y completa sus campos: `name`, `description`, `technologies`, `path`, `repository` y `active`. `name` y `path` son obligatorios: si falta alguno, consúltalo con el usuario antes de registrar el proyecto; no los inventes ni los dejes vacíos. Los campos `repository` y `active` también son obligatorios: `repository` puede quedar vacío si el proyecto no tiene remoto y `active` comienza en `false` salvo indicación expresa del usuario. Como máximo un proyecto puede tener `active: true`. Cada proyecto registrado es un objeto con esa estructura. Los proyectos no necesitan contener agentes; no copies las definiciones de agentes de la fábrica a los proyectos.

Al registrar un proyecto nuevo, no reemplaces el proyecto activo existente: conserva su `active: true` a menos que el usuario indique explícitamente que el nuevo proyecto será el activo. En ese caso, cambia el proyecto activo anterior a `false` y el nuevo a `true`. Al cambiar solamente el estado `active` para seleccionar otro proyecto, conserva los demás campos y cambia el activo anterior a `false` en la misma operación.

Para registrar un proyecto es obligatorio contar con un repositorio Git local; el remoto es opcional. Comprueba el estado de Git sin modificarlo. Si no existe un repositorio local, pregunta si se desea crear uno; si no se autoriza o la creación falla, no registres el proyecto. Si se autoriza, pregunta si será solo local o también remoto en GitHub. La ausencia de remoto no significa que falte el repositorio local: no reinicialices ni cambies repositorios existentes sin autorización. Para uno nuevo, `devops` prepara Gitflow con `main` y `develop` locales, dejando `develop` activa. Si no existe `README.md`, crea uno predeterminado con el nombre del proyecto y su descripción cuando esté disponible; no sobrescribas un README existente. Una vez autorizada la creación del repositorio, realiza el commit inicial automáticamente con solo `README.md` y el mensaje `docs: add initial README`, sin pedir una confirmación adicional. No incluyas otros archivos existentes en ese commit.

Para crear el remoto en GitHub, solicita y confirma propietario, nombre y visibilidad. Los commits posteriores al inicial requieren confirmación de los archivos exactos y el mensaje; el push siempre requiere una confirmación separada que identifique remoto, rama y commits, según [Control de versiones](#control-de-versiones). Si el usuario rechaza algún paso o este falla, informa el resultado y el estado real, sin fingir éxito. El campo `repository` debe reflejar la realidad: no inventes una URL; déjalo vacío si no existe un remoto.

Para responder a «lista de proyectos registrados», lee `projects.json` y muestra los campos `name`, `path` y `active` de cada entrada. No uses como fuente `PLAN.md` ni otros documentos, que pueden estar desactualizados. No modifiques `projects.json` al responder.

## Flujo entre agentes

```mermaid
flowchart TD
    U([Usuario]) --> C[Responsable de la solicitud]
    C -->|Solo si se solicita| O[orquestador]
    C -->|Delegación directa| AR[analista-requisitos]
    O --> AR
    AR -->|Alcance con interfaz| DU[disenador-ui-ux]
    AR -->|Sin interfaz| AQ[arquitecto]
    DU -->|Decisiones UX/UI| AQ[arquitecto]
    AQ -->|Plan y tareas coherentes| PU[pruebas-unitarias]
    PU -->|Pruebas escritas| DA[desarrollador-angular]
    DA -->|Pruebas en verde| DK[documentador-codigo]
    DK -->|Incumplimientos| DA
    DK -->|Documentación de código lista| DC[documentador]
    DC -->|Documentación general lista| QA[qa]
    QA -->|Fallos| R[Responsable de la corrección]
    QA -->|Resultado validado| RV[revisor]
    RV -->|Rechazado| R
    R -->|Verificaciones necesarias| QA
    RV -->|Aprobado| DO[devops]
    DO --> C
    C --> U
```