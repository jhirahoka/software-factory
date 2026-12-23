# Software Factory

Flujo de desarrollo basado en **SDLC** (ciclo de vida del desarrollo de software) con **TDD** (desarrollo guiado por pruebas): las pruebas unitarias se escriben antes de implementar, y la implementación avanza hasta que pasen.

> **Versión 0.13.0-beta.36:** la fábrica sigue en desarrollo; el flujo, las plantillas y los agentes pueden cambiar entre versiones.

## Índice

- [Cómo empezar](#cómo-empezar)
- [Configuración de la fábrica](#configuración-de-la-fábrica)
- [Flujo SDLC con TDD](#flujo-sdlc-con-tdd)
- [Agentes](#agentes)
- [Skills operativos](#skills-operativos)
- [Hooks](#hooks)
- [Principios de desarrollo](#principios-de-desarrollo)
- [Control de versiones](#control-de-versiones)
- [Proyectos registrados](#proyectos-registrados)
- [Estado de la fábrica](#estado-de-la-fábrica)

## Cómo empezar

Orden de uso: registra el proyecto, describe un requerimiento, apruébalo una vez aclarado y confirma los commits, push y PR. Para coordinar todo el flujo, pídelo explícitamente al `orquestador`. Los ejemplos usan nombres inventados.

### 1. Registrar el proyecto

| Dato | Obligatorio | Detalle |
|---|---:|---|
| `name` | Sí | Identificador concreto del proyecto. |
| `path` | Sí | Ruta del proyecto desde la raíz de la fábrica. |
| `description` | No | Descripción corta. |
| `technologies` | No | Lista de tecnologías. |

Si falta `name` o `path`, el agente los pregunta y espera. Si la ruta no tiene Git, pide autorización para crearlo; si la rechazas, no registra el proyecto. `specs` lo gestiona el agente. No se pide repositorio remoto.

> Registra el proyecto `tienda-web` en `projects\tienda-web`. Es una tienda en línea de zapatos. Usa Angular y TypeScript.

Cada petición identifica su proyecto por nombre o ruta, según [Proyecto de cada petición](.agents/skills/gestion-proyectos/references/registro.md#proyecto-de-cada-petición). Si no queda uno único, el agente pregunta.

> En `tienda-web`, añade un filtro de tallas al catálogo.

Para trabajar en varios proyectos a la vez, abre una sesión por proyecto: cada una identifica el suyo. Con `herdr.enabled: true`, las terminales por rol se comparten entre sesiones y ese modo no cubre sesiones simultáneas.

### 2. Describir el requerimiento

| Dato | Detalle |
|---|---|
| `objective` | Qué se quiere lograr. |
| `scope.in_scope` | Qué incluye. |
| `scope.out_of_scope` | Qué no incluye. |
| `acceptance_criteria` | Criterios verificables para dar el requerimiento por terminado. |
| `constraints` | Restricciones técnicas, de plazo o de otro tipo. |

Cuéntalo en lenguaje natural; el agente lo valida contra [la plantilla](templates/requirement.json), pregunta lo que falte o sea ambiguo y no inventa respuestas. No se planifica mientras haya preguntas abiertas o criterios sin definir y verificar.

> Quiero que los clientes puedan guardar productos en una lista de favoritos. Incluye un botón de corazón en cada producto y la página «Mis favoritos»; no incluye compartir la lista ni notificaciones de bajadas de precio. Está terminado cuando un usuario con sesión puede agregar y quitar un favorito, la lista se conserva al volver a entrar y la página carga en menos de 2 segundos con 100 favoritos. Restricciones: sin librerías nuevas y entrega antes de fin de mes.

Una descripción incompleta («Quiero una lista de favoritos») recibe preguntas sobre quién la usa, qué queda fuera y cómo se verifica.

### 3. Aprobar y confirmar

- **Requerimiento:** aprueba el ya aclarado («Aprobado. Continúa.»). El agente crea `.specs\<proyecto>\NNN-nombre-requerimiento\`, lo anota en `specs` y avanza el [flujo SDLC](#flujo-sdlc-con-tdd).
- **Commits, push y PR:** el agente te muestra los datos y espera tu confirmación ([Control de versiones](#control-de-versiones)). Responde «Sí, confirmo» o pide el cambio, por ejemplo «No, cambia el mensaje a `feat(favoritos): add favorites page`».

> Commit en `tienda-web`. Archivos: `src/app/favoritos/favoritos.component.ts`, `src/app/favoritos/favoritos.component.spec.ts`. Mensaje: `feat(favoritos): add favorites list`. ¿Confirmas?

## Configuración de la fábrica

`settings.json` en la raíz controla el uso de Herdr, los roles activos y el modelo de cada rol en Claude Code y Copilot.

| Opción | `true` | `false` |
|---|---|---|
| `herdr.enabled` | Los agentes delegados trabajan en pestañas de Herdr ([guía de Herdr](guides/herdr-equipo.md)). | Trabajan como agentes de la sesión, sin pestañas. |

El canal de delegación en cada caso se decide según la [delegación](guides/delegacion.md#elección-del-canal).

Dentro de `herdr`, `defaults` y `roles` definen con qué CLI se abre la pestaña de cada rol: `defaults` vale para todos y `roles` cambia solo lo que difiera. Los agentes de la sesión no los usan.

```json
"herdr": {
  "enabled": true,
  "defaults": { "cli": "copilot" },
  "roles": { "arquitecto": { "cli": "claude" } }
}
```

`cli` admite `copilot` (GitHub Copilot CLI, el valor si falta) o `claude` (Claude Code). Los roles son los de la [tabla de agentes](#agentes) salvo el orquestador, que no se abre con el script.

`claude.models` y `copilot.models` fijan el modelo de cada rol en su CLI, tanto en agentes de la sesión como en pestañas de Herdr:

```json
"claude": { "models": { "arquitecto": "opus", "devops": "haiku" } },
"copilot": { "models": { "arquitecto": "auto", "devops": "claude-haiku-5.5" } }
```

Un rol que no figure usa el modelo de la sesión. En Claude Code se admiten `opus`, `sonnet`, `haiku`, `inherit` o el identificador completo, y `auto` equivale a no indicarlo. En Copilot, `auto` deja que Copilot elija para ese rol aunque la sesión use otro modelo. Tras cambiarlos a mano, regenera los adaptadores con `verificar_sincronia.py --regenerar` (si los cambia un agente, lo hace el [hook](#hooks)); en ambos casos abre una sesión nueva.

### Roles desactivados

El bloque `roles`, en la raíz, activa o desactiva cualquier rol de la [tabla de agentes](#agentes) salvo `orquestador`. Un rol omitido está activo. No confundir con `herdr.roles`, que solo elige la CLI.

```json
"roles": { "qa": false, "disenador-ui-ux": false }
```

A un rol desactivado no se le delega ni se le abre pestaña, y no cuenta como agente requerido no disponible. La tabla se genera desde [`roles.json`](roles.json) (`sin_rol`): edítala allí y ejecuta `verificar_sincronia.py --regenerar`.

<!-- generado:roles-desactivados -->
| Rol desactivado | Qué pasa con su fase |
|---|---|
| `analista-requisitos`, `arquitecto`, `desarrollador-angular`, `devops` | La hace la sesión principal, porque las demás fases necesitan su resultado. Sus compuertas se mantienen. |
| `disenador-ui-ux`, `documentador-codigo`, `documentador` | Se omite. |
| `pruebas-unitarias` | Se omite. No se exigen pruebas previas ni la evidencia. Las pruebas existentes deben seguir en verde. |
| `qa` | Se omite su validación. |
| `revisor` | Se omite su aprobación. |
<!-- /generado:roles-desactivados -->

Las reglas, compuertas y diagramas de la fábrica que exigen un rol se aplican según esta tabla. Las confirmaciones del usuario (commit, push, despliegue) se mantienen siempre.

La configuración no es válida si `roles` no es un objeto, incluye `orquestador` o un rol inexistente, o tiene un valor no booleano. En ese caso el contexto de inicio y `despertar_equipo.py` muestran el motivo, y la [compuerta de delegación](#hooks) bloquea los roles de la fábrica.

### Librería de diseño

`design.library` en `settings.json` elige la librería de diseño visual que `disenador-ui-ux` usa además de `diseno-frontend`. Solo puede haber una activa y, por defecto, es `none`. Solo la elegida genera adaptadores en `.claude/` y `.github/`; las demás tienen su skill en `.agents/skills/`, pero no se cargan.

```json
"design": { "library": "impeccable" }
```

Valores: `none`, `design-taste-frontend`, `frontend-design`, `web-design-guidelines`, `awwwards-web-design`, `ui-ux-pro-max` e `impeccable`. Un valor desconocido se avisa al iniciar sesión y la sincronía no toca ningún adaptador.

Tras cambiarla, regenera los adaptadores con `verificar_sincronia.py --regenerar` y abre una sesión nueva. Con `impeccable` se añaden cinco agentes (`impeccable-asset-producer`, `impeccable-documenter`, `impeccable-finish-reviewer`, `impeccable-manual-edit-applier` e `impeccable-motion-reviewer`). No son roles de la fábrica: no figuran en `roles` ni en la tabla de agentes. El flujo con cada fase está en [librería de diseño](.agents/skills/diseno-frontend/references/libreria-diseno.md).

### Medición de coste

`python scripts/medir_coste.py` resume el consumo por agente, fase y modelo a partir de los registros locales de Claude Code (tokens) y Copilot (tokens y AIC). `--desde` y `--hasta` (`AAAA-MM-DD`, UTC) acotan el periodo, por ejemplo al de un requerimiento.

`--reporte <carpeta del requerimiento>` crea, una sola vez, `evidencias/coste.md` con la [plantilla](templates/reporte.md): AIC y porcentaje del plan de Copilot, y tokens de Claude Code. La cuota del plan se consulta con `gh` (una API no documentada); si falla, el porcentaje queda como `—`. Lo genera quien prepara el commit del requerimiento, según [Flujos Git](.agents/skills/flujos-git/references/confirmaciones.md#reporte-de-coste-del-requerimiento).

## Flujo SDLC con TDD

| Fase | Responsabilidades |
|---|---|
| 1. Requisitos | Recopilar necesidades de stakeholders, priorizarlas y definir el alcance. |
| 2. Especificación | Describir qué y por qué, con historias de usuario y criterios de aceptación. |
| 3. Aclaración | Detectar y resolver ambigüedades y preguntas abiertas antes de planificar. |
| 4. Diseño y plan | Si el alcance incluye una interfaz y `disenador-ui-ux` está [activo](#roles-desactivados), este define la experiencia —flujos, interacciones, estados, accesibilidad y dirección visual— y entrega sus decisiones al arquitecto. Si no, el `arquitecto` procede directamente con arquitectura (según [Principios de desarrollo](#principios-de-desarrollo)), tecnologías, modelos de datos e interfaces. |
| 5. Tareas | Dividir el plan en tareas pequeñas, ordenadas, con dependencias y verificables. |
| 6. Análisis de coherencia | Verificar que especificación, plan y tareas sean consistentes y sin huecos. |
| 7. Pruebas unitarias | Escribir primero las pruebas unitarias del comportamiento esperado (deben fallar). En un proyecto Angular nuevo, o si `tasks.md` prevé un andamiaje previo, antes `desarrollador-angular` prepara el andamiaje y lo entrega a `pruebas-unitarias`. |
| 8. Implementación | Escribir el código según las tareas hasta que las pruebas pasen (`desarrollador-angular`), con cambios mínimos y enfocados. Después, en este orden: 1º documentar el código y la arquitectura de los módulos afectados (`documentador-codigo`); 2º actualizar el README y las guías de uso afectadas (`documentador`). Ambos pasos ocurren antes de la fase 9 y de la fase 10. |
| 9. Revisión | Validar el resultado, revisar código y pruebas, corregir hallazgos y obtener aprobación. Con `design.library` en `impeccable` y una interfaz, antes de QA se encarga la [revisión de diseño](#librería-de-diseño). |
| 10. Despliegue | Desplegar el cambio, con plan de reversión y verificación posterior. |
| 11. Mantenimiento | Monitorear, corregir errores y mejorar. Actualizar la documentación afectada: la de código por `documentador-codigo` y la operativa por `devops`. `documentador` no interviene en esta fase. |

**Contexto de trabajo.** La fábrica es el contexto de orquestación. El código y los demás cambios pertenecen al proyecto identificado en cada petición; las especificaciones pertenecen a la fábrica y nunca se guardan dentro del proyecto. Cada requerimiento aprobado (o en [borrador](.agents/skills/documentacion-especificaciones/references/artefactos-evidencias.md#borrador)) se guarda en la carpeta de su proyecto, por ejemplo `<factory-root>\.specs\tienda-web\001-nombre-requerimiento\`, con los artefactos y la ruta que fijan [artefactos y evidencias](.agents/skills/documentacion-especificaciones/references/artefactos-evidencias.md).

Las reglas completas de ubicación, aclaración, responsabilidades y evidencias están en el [skill de documentación y especificaciones](.agents/skills/documentacion-especificaciones/SKILL.md) y el [skill SDLC con TDD](.agents/skills/sdlc-tdd/SKILL.md). La coordinación (delegación, estado, bloqueos y compuertas) está en [`orquestador`](.agents/orquestador.agent.md).

### Diagrama de flujo

```mermaid
flowchart TD
    A[Requisitos] --> B[Especificación]
    B --> C[Aclaración]
    C --> AP{¿Usuario aprueba el requerimiento?}
    AP -- No --> C
    AP -- Sí --> D{¿Interfaz y disenador-ui-ux activo?}
    D -- Sí --> DU[Diseño UX/UI]
    DU --> P[Plan arquitectónico]
    D -- No --> P
    P --> E[Tareas]
    E --> F{Análisis de coherencia}
    F -- Inconsistente --> D
    F -- Coherente --> G[Pruebas unitarias]
    G --> H[Implementación]
    H --> I{¿Pruebas en verde?}
    I -- No --> H
    I -- Sí --> DC[Documentación de código]
    DC --> DG[Documentación general y guías]
    DG --> Q[QA valida contra criterios de aceptación]
    Q --> QF{¿QA valida?}
    QF -- No --> R[Corrección por el responsable]
    QF -- Sí --> J[Revisión de código y seguridad]
    J --> K{¿Aprobado?}
    K -- No --> R
    R -->|Verificaciones necesarias| Q
    K -- Sí --> OP{¿Usuario solicita commit, push, PR o despliegue?}
    OP -- Ninguna --> W[Espera la decisión del usuario]
    OP -- Una operación --> CF{¿Usuario confirma esa operación?}
    CF -- Rechaza --> W
    CF -- Pide cambios --> R
    CF -- Sí --> EX[Se ejecuta solo esa operación]
    EX --> OP
    EX -- Despliegue --> L[Despliegue]
    L --> M[Mantenimiento]
    M -. Nuevas necesidades .-> A
    X[Rol desactivado: se omite su fase] -.-> Q
    X -.-> J
```

## Agentes

Definidos de forma portable en [`.agents\`](.agents/) y como adaptadores disponibles para Claude Code en [`.claude\agents\`](.claude/agents/) y para Copilot en [`.github\agents\`](.github/agents/).

Todos los agentes aplican las [reglas compartidas de uso eficiente del contexto y los tokens](.agents/skills/uso-eficiente-contexto/SKILL.md): contexto pertinente, referencias a artefactos, consultas acotadas y respuestas breves, sin omitir validaciones ni aprobaciones.

El agente `orquestador` solo se invoca mediante solicitud explícita del usuario. Sin esa solicitud, la tarea se delega directamente al subagente apropiado; no se atribuye al `orquestador` una coordinación que no fue activada. Con o sin él rige el [trabajo directo](AGENTS.md#trabajo-directo).

La columna «Fases» se genera desde [`roles.json`](roles.json): edítala allí y ejecuta `verificar_sincronia.py --regenerar`.

<!-- generado:agentes -->
| Agente | Fases | Rol |
|---|---|---|
| `orquestador` | 1–11 | Coordina el flujo y delega cada fase al agente responsable, salvo el trabajo directo y los [roles desactivados](#roles-desactivados); si un agente no está disponible, informa el bloqueo en lugar de asumir su rol. |
| `analista-requisitos` | 1–3 | Levanta requisitos, redacta la especificación y plantea preguntas de aclaración. |
| `disenador-ui-ux` | 4 (condicional) | Si está [activo](#roles-desactivados) y el requerimiento incluye interfaz, define flujos, interacciones, estados, accesibilidad y dirección visual como insumo para el plan técnico. |
| `arquitecto` | 4–6 | Diseña el plan, divide tareas y verifica la coherencia entre especificación, plan y tareas. |
| `desarrollador-angular` | 8 | Implementa funcionalidades en Angular hasta que las pruebas pasen; no escribe documentación técnica del código. |
| `documentador-codigo` | 8, 11 | Documenta el código con JSDoc/TSDoc, añade comentarios solo para lógica no obvia y mantiene la documentación de arquitectura, módulos y ejemplos de uso. En `.ts` solo añade o edita comentarios; nunca cambia la lógica ni el código. |
| `pruebas-unitarias` | 7 | Escribe primero las pruebas unitarias enfocadas del comportamiento esperado. |
| `qa` | 9 | Valida el resultado contra los criterios de aceptación y reporta fallos. |
| `revisor` | 9 | Hace revisión de código y de seguridad, y aprueba o rechaza. |
| `devops` | 10–11 | Administra Git (ramas, commits, push y PRs), despliega, define la reversión, monitorea y mantiene la documentación operativa. |
| `documentador` | 8 | Mantiene el README, la documentación general y las guías de uso del proyecto; actúa después de `documentador-codigo` y antes de QA y devops. Enlaza la documentación de código de `documentador-codigo` sin copiarla. |
<!-- /generado:agentes -->

Las definiciones portables viven en `.agents\`; el frontmatter conserva únicamente nombre y descripción. Como excepción, los agentes de `impeccable` de solo lectura declaran `tools` o `disallowedTools`: el adaptador de Claude Code las aplica y el de Copilot no las recibe. Las demás capacidades las controla cada plataforma que carga los agentes.

### Reparto de la documentación

Para evitar duplicidades, cada tipo de documentación tiene un único responsable; ningún agente copia el contenido de otro, sino que lo enlaza (las ediciones pequeñas admiten [trabajo directo](AGENTS.md#trabajo-directo)):

| Documentación | Responsable |
|---|---|
| Especificaciones en `.specs\` (`spec.md`) | `analista-requisitos` |
| Plan y tareas en `.specs\` (`plan.md`, `tasks.md`) | `arquitecto` |
| JSDoc/TSDoc del código, comentarios de lógica no obvia, arquitectura y módulos, ejemplos de código | `documentador-codigo` |
| `README.md`, documentación general del proyecto y guías de uso | `documentador` |
| Guías operativas, despliegue y Git | `devops` |

Las fases y los límites de cada responsable figuran en la [tabla de agentes](#agentes); los documentos de arquitectura siguen los [Principios de desarrollo](#principios-de-desarrollo).

### Preguntas al usuario

Las preguntas al usuario siguen la regla de [AGENTS.md](AGENTS.md#flujo-y-agentes): se formulan con `ask user`, nunca en texto plano.

### Flujo entre agentes

```mermaid
flowchart TD
    U([Usuario]) --> C[Responsable de la solicitud]
    C -->|Solo si se solicita| O[orquestador]
    C -->|Delegación directa| AR[analista-requisitos]
    C -->|Trabajo directo: commit, push, PR, cambios pequeños| TD[Sesión principal u orquestador sin delegar]
    TD -->|Cambio de código| RV
    TD -->|Sin código| U
    O --> AR
    AR -->|Con interfaz| DU[disenador-ui-ux]
    AR -->|Sin interfaz| AQ[arquitecto]
    DU -->|Decisiones UX/UI| AQ[arquitecto]
    AQ -->|Plan y tareas coherentes| PU[pruebas-unitarias]
    AQ -->|Proyecto Angular nuevo| DA[desarrollador-angular]
    DA -->|Andamiaje listo| PU
    PU -->|Pruebas escritas| DA
    DA -->|Pruebas en verde| DK[documentador-codigo]
    DK -->|Incumplimientos| DA
    DK -->|Documentación de código lista| DC[documentador]
    DC -->|Documentación general lista| QA[qa]
    QA -->|Fallos| R[Responsable de la corrección]
    QA -->|Resultado validado| RV[revisor]
    RV -->|Rechazado| R
    R -->|Verificaciones necesarias| QA
    RV -->|Aprobado| CU[Commit, push, PR o despliegue: solo con confirmación]
    CU -->|Confirmada| DO[devops ejecuta solo esa operación]
    CU -->|Rechaza| W[Espera la decisión del usuario]
    CU -->|Pide cambios| R
    DO --> C
    C --> U
```

> **Nota:** el diagrama supone todos los roles activos. Según [Roles desactivados](#roles-desactivados), cualquiera salvo `orquestador` se puede desactivar en `settings.json` y su fase se omite o la asume la sesión principal.

### Ejecución de agentes en Herdr

El orquestador gestiona la ejecución en Herdr conforme a [sus reglas](.agents/orquestador.agent.md), a las reglas comunes de [delegación](guides/delegacion.md) y al procedimiento único de [Despertar el equipo de un proyecto en Herdr](guides/herdr-equipo.md), que también establece cómo preparar agentes en espera. Con `herdr.enabled: true`, se delega siempre en pestañas, abiertas con [`despertar_equipo.py`](scripts/despertar_equipo.py), y si Herdr no está disponible se informa el bloqueo; con `herdr.enabled: false`, se delega mediante agentes de la sesión (ver [Configuración](#configuración-de-la-fábrica)). El script omite los [roles desactivados](#roles-desactivados) y da error si se pide uno.

Pruebas del script: `python -m unittest discover -s scripts/tests`.

## Skills operativos

Las reglas reutilizables están separadas del resumen público:

| Skill | Uso |
|---|---|
| [`sdlc-tdd`](.agents/skills/sdlc-tdd/SKILL.md) | Fases, compuertas, responsabilidades y evidencias del SDLC con TDD. |
| [`principios-desarrollo`](.agents/skills/principios-desarrollo/SKILL.md) | Clean Architecture, SOLID, KISS y Clean Code. |
| [`ponytail`](.agents/skills/ponytail/SKILL.md) | El cambio completo más pequeño al implementar (externo, en `skills-lock.json`). |
| [`validacion-qa`](.agents/skills/validacion-qa/SKILL.md) | Validación funcional contra criterios de aceptación. |
| [`revision-codigo`](.agents/skills/revision-codigo/SKILL.md) | Revisión de código y seguridad en solo lectura. |
| [`documentacion-especificaciones`](.agents/skills/documentacion-especificaciones/SKILL.md) | Artefactos, aclaraciones y reparto de documentación. |
| [`diseno-frontend`](.agents/skills/diseno-frontend/SKILL.md) | Dirección visual, UX/UI y entrega de decisiones al arquitecto. |
| [`flujos-git`](.agents/skills/flujos-git/SKILL.md) | Gitflow, commits, push y pull requests. |
| [`gestion-proyectos`](.agents/skills/gestion-proyectos/SKILL.md) | Registro, consulta y administración de proyectos y repositorios. |
| [`despliegue-mantenimiento`](.agents/skills/despliegue-mantenimiento/SKILL.md) | Despliegue aprobado, reversión, mantenimiento y documentación operativa. |
| [`angular-developer`](.agents/skills/angular-developer/SKILL.md) | Guías y referencias de Angular moderno (externo, en `skills-lock.json`). |
| [`desarrollo-angular`](.agents/skills/desarrollo-angular/SKILL.md) | Reglas propias de implementación Angular segura y reactiva. |
| [`angular-new-app`](.agents/skills/angular-new-app/SKILL.md) | Creación de aplicaciones con Angular CLI (externo, en `skills-lock.json`). |
| [`design-taste-frontend`](.agents/skills/design-taste-frontend/SKILL.md) | Criterio de diseño frontend con referencias y librería propias (externo, en `skills-lock.json`; librería de diseño). |
| [`frontend-design`](.agents/skills/frontend-design/SKILL.md) | Dirección visual distintiva para interfaces nuevas o rediseñadas (externo, en `skills-lock.json`; librería de diseño). |
| [`web-design-guidelines`](.agents/skills/web-design-guidelines/SKILL.md) | Revisión de la interfaz frente a las guías de diseño web (externo, en `skills-lock.json`; librería de diseño). |
| [`awwwards-web-design`](.agents/skills/awwwards-web-design/SKILL.md) | Diseño de sitios de calidad premiada (externo, en `skills-lock.json`; librería de diseño). |
| [`ui-ux-pro-max`](.agents/skills/ui-ux-pro-max/SKILL.md) | Inteligencia de diseño UI/UX con estilos, paletas, tipografías y guías de UX consultables (externo, en `skills-lock.json`; librería de diseño). |
| [`impeccable`](.agents/skills/impeccable/SKILL.md) | Diseño, revisión y pulido de interfaces, con sus agentes (externo, instalado con `npx impeccable install`, fuera de `skills-lock.json`; librería de diseño). |
| [`unit-testing`](.agents/skills/unit-testing/SKILL.md) | Convenciones agnósticas de pruebas unitarias. |
| [`uso-eficiente-contexto`](.agents/skills/uso-eficiente-contexto/SKILL.md) | Asignación acotada, exploración, ejecución e informes. |
| [`mantenimiento-fabrica`](.agents/skills/mantenimiento-fabrica/SKILL.md) | Concisión, deduplicación y sincronía de agentes, skills, guías y adaptadores. |

## Hooks

La lógica de los hooks vive en [`.hooks\`](.hooks/) y es independiente de la plataforma. `verificar_sincronia.py --regenerar` genera su configuración en `.claude\settings.json` (Claude Code) y `.github\hooks\` (Copilot); no la edites a mano. Requieren Python.

| Hook | Efecto |
|---|---|
| [`proteger_adaptadores.py`](.hooks/proteger_adaptadores.py) | Bloquea editar o crear a mano en `.claude\agents`, `.claude\skills`, `.github\agents` y `.github\skills`. Revisa también las rutas de `apply_patch`; no intercepta escrituras por shell. |
| [`limitar_por_rol.py`](.hooks/limitar_por_rol.py) | Antes de usar una herramienta: en un subagente o pestaña de Herdr de un rol de `.agents\`, solo `devops` y `orquestador` ejecutan escrituras Git y `revisor` no edita archivos. Límites en [`.hooks/README.md`](.hooks/README.md). |
| [`compuerta_delegacion.py`](.hooks/compuerta_delegacion.py) | Antes de delegar: bloquea los [roles desactivados](#roles-desactivados) y las configuraciones de `roles` no válidas. Con `herdr.enabled: true` bloquea la delegación de sesión a roles de `.agents\` (salvo `orquestador`). En `arquitecto` y `desarrollador-angular` exige la carpeta del requerimiento y los marcadores de evidencia. Límites en [`.hooks/README.md`](.hooks/README.md). |
| [`comprobar_sincronia.py`](.hooks/comprobar_sincronia.py) | Posterior a editar: tras cambiar `README.md`, `settings.json`, `roles.json`, `.agents\` o `guides\`, ejecuta `verificar_sincronia.py` y avisa al agente de los problemas; no bloquea. Tras cambiar `settings.json`, `roles.json` o `.agents\`, regenera antes los adaptadores y las tablas generadas. No intercepta escrituras por shell ni cambios hechos a mano: ahí usa `--regenerar`. |
| [`validar_proyectos.py`](.hooks/validar_proyectos.py) | Posterior a editar: tras cambiar `projects.json`, comprueba las [reglas del registro](.agents/skills/gestion-proyectos/references/registro.md) (JSON, campos obligatorios, rutas de specs y `state` según las fases SDLC) y avisa al agente; no bloquea ni modifica. Tampoco intercepta escrituras por shell. |
| [`cargar_contexto.py`](.hooks/cargar_contexto.py) | Inicio de sesión: carga en contexto `herdr.enabled` y los roles desactivados de `settings.json`, y todos los proyectos registrados con sus specs y fase; no bloquea ni modifica. |

Pruebas: `python -m unittest discover -s .hooks/tests`.

## Principios de desarrollo

Todo el código sigue **Clean Architecture**, **SOLID**, **KISS** y **Clean Code**. El procedimiento completo y la aplicación por rol están en el [skill de principios de desarrollo](.agents/skills/principios-desarrollo/SKILL.md).

| Rol | Función |
|---|---|
| `arquitecto` | Define límites y responsabilidades. |
| `desarrollador-angular` | Los aplica al implementar. |
| `pruebas-unitarias` | Los aplica a las pruebas. |
| `documentador-codigo` | Si detecta un incumplimiento, lo devuelve al llamador antes de QA y revisión; no corrige código. |
| `revisor` | Verifica su cumplimiento. |

## Control de versiones

Se usan **Conventional Commits** y **Gitflow**:

- Commits: `<tipo>(<ámbito opcional>): <descripción>`, con el mensaje en inglés, por ejemplo `feat(auth): add login`. El título y el ámbito, si corresponde, se infieren de los diffs de los archivos que se incluirán. Tipos habituales: `feat`, `fix`, `docs`, `refactor`, `test`, `build`, `ci` y `chore`. Los cambios incompatibles se indican con `!` o `BREAKING CHANGE:` en el pie.
- `master` contiene las versiones publicadas; `develop` integra el trabajo para la próxima versión.
- Versiones: SemVer; el salto de cada bump sigue [Número de versión (SemVer)](.agents/skills/flujos-git/references/gitflow-commits.md#número-de-versión-semver).

| Rama | Parte de | Se integra en |
|---|---|---|
| `feature/<nombre>` | `develop` | `develop` |
| `release/<versión>` | `develop` | `master` y `develop` |
| `hotfix/<nombre>` | `master` | `master` y `develop` |

Los commits, push y PR requieren solicitud y confirmación explícitas del usuario, con los datos que indica [Confirmaciones obligatorias](.agents/skills/flujos-git/references/confirmaciones.md). La excepción es el commit inicial de un repositorio nuevo, según [Proyectos registrados](#proyectos-registrados). No se reescribe el historial.

Todo commit que cambie el comportamiento de la fábrica añade su entrada a [`CHANGELOG.md`](CHANGELOG.md) en `[Sin publicar]`. Un commit que cambie la versión pide además aprobación explícita del version bump, con la versión actual y la nueva. El commit de versión mueve `[Sin publicar]` a `[x.y.z]` con su fecha.

Quien hace el commit, push o PR (la sesión principal, el orquestador o `devops`, según el [trabajo directo](AGENTS.md#trabajo-directo)) aplica estas reglas. Al solicitar `commit <nombre del proyecto>`, resuelve el proyecto en `projects.json` y usa su repositorio local. El procedimiento operativo detallado está en [Flujos Git](.agents/skills/flujos-git/SKILL.md).

## Proyectos registrados

La lista de proyectos registrados está en `projects.json`, en la raíz de la fábrica. Cada entrada usa `templates/project.json`. El campo opcional `specs` es una lista de objetos: cada uno tiene `path`, una ruta relativa a la raíz de la fábrica hasta `spec.md`, y `state`, el nombre exacto de una fase de la tabla SDLC, sin el prefijo numérico (por ejemplo, `Requisitos`), según [Flujo SDLC con TDD](#flujo-sdlc-con-tdd). Si no hay especificaciones, la lista está vacía (`[]`). La identificación del proyecto de cada petición y la escritura del registro están en [el registro de proyectos](.agents/skills/gestion-proyectos/references/registro.md).

El registro, la creación de repositorios locales o remotos y la consulta de la lista siguen [Gestión de proyectos](.agents/skills/gestion-proyectos/SKILL.md).

## Estado de la fábrica

Tareas completadas y pendientes: [TODO.md](TODO.md).
