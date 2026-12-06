# Software Factory

Flujo de desarrollo basado en **SDLC** (ciclo de vida del desarrollo de software) con **TDD** (desarrollo guiado por pruebas): las pruebas unitarias se escriben antes de implementar, y la implementación avanza hasta que pasen.

## Control de versiones

Se usan **Conventional Commits** y **Gitflow**:

- Commits: `<tipo>(<ámbito opcional>): <descripción>`, con el mensaje en inglés, por ejemplo `feat(auth): add login`. El título y el ámbito, si corresponde, se infieren de los diffs de los archivos que se incluirán. Tipos habituales: `feat`, `fix`, `docs`, `refactor`, `test`, `build`, `ci` y `chore`. Los cambios incompatibles se indican con `!` o `BREAKING CHANGE:` en el pie.
- `main` contiene las versiones publicadas; `develop` integra el trabajo para la próxima versión.
- `feature/<nombre>` parte de `develop` y se integra de vuelta en `develop`.
- `release/<versión>` parte de `develop` y se integra en `main` y `develop`.
- `hotfix/<nombre>` parte de `main` y se integra en `main` y `develop`.

Los commits, push y PR requieren solicitud y confirmación explícitas del usuario: para un commit, los archivos exactos y el mensaje; para un push, el remoto, la rama y los commits; para un PR, las ramas base y head, el título y la descripción. No se reescribe el historial.

## Flujo SDLC con TDD

| Fase | Responsabilidades |
|---|---|
| 1. Requisitos | Recopilar necesidades de stakeholders, priorizarlas y definir el alcance. |
| 2. Especificación | Describir qué y por qué, con historias de usuario y criterios de aceptación. |
| 3. Aclaración | Detectar y resolver ambigüedades y preguntas abiertas antes de planificar. |
| 4. Plan y diseño | Definir arquitectura, tecnologías, modelos de datos e interfaces. |
| 5. Tareas | Dividir el plan en tareas pequeñas, ordenadas, con dependencias y verificables. |
| 6. Análisis de coherencia | Verificar que especificación, plan y tareas sean consistentes y sin huecos. |
| 7. Pruebas unitarias | Escribir primero las pruebas unitarias del comportamiento esperado (deben fallar). |
| 8. Implementación | Escribir el código según las tareas hasta que las pruebas pasen, con cambios mínimos y enfocados. |
| 9. Revisión | Validar el resultado, revisar código y pruebas, corregir hallazgos y obtener aprobación. |
| 10. Despliegue | Desplegar el cambio, con plan de reversión y verificación posterior. |
| 11. Mantenimiento | Monitorear, corregir errores, mejorar y actualizar la documentación. |

Las especificaciones se almacenan en `.specs\`, cada requerimiento en su propia carpeta con número de orden (p. ej. `.specs\001-nombre\`).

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
    I -- Sí --> J[Revisión del resultado]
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
| `desarrollador-angular` | 8 | Implementa funcionalidades en Angular y actualiza la documentación técnica ligada directamente al código. |
| `pruebas-unitarias` | 7 | Escribe primero las pruebas unitarias enfocadas del comportamiento esperado. |
| `qa` | 9 | Valida el resultado contra los criterios de aceptación y reporta fallos. |
| `revisor` | 9 | Hace revisión de código y de seguridad, y aprueba o rechaza. |
| `devops` | 10–11 | Administra Git (ramas, commits, push y PRs), despliega, define la reversión, monitorea y mantiene la documentación operativa. |
| `documentador` | 2, 8, 11 | Mantiene el README y la documentación general; coordina su coherencia con la documentación técnica del desarrollador. |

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

Fable se asigna a las pruebas unitarias y a la implementación Angular por su enfoque en programación avanzada; Opus a arquitectura y revisión; Sonnet a requisitos, QA y DevOps; y Haiku a documentación.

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

Para `revisor`, `shell` no proporciona aislamiento de solo lectura; sigue sujeto a las reglas existentes de solo lectura.

## Ejecución de agentes en Herdr

El orquestador gestiona la ejecución de agentes en Herdr; las reglas operativas están en [orquestador.agent.md](.github/agents/orquestador.agent.md).

| Pestaña | Agentes |
|---|---|
| `1-3 Requisitos y especificación` | `analista-requisitos`, `documentador` |
| `4-6 Plan y coherencia` | `arquitecto` |
| `7 Pruebas unitarias` | `pruebas-unitarias` |
| `8 Implementación` | `desarrollador-angular` |
| `9 Revisión` | `qa`, `revisor` |
| `10-11 Despliegue y mantenimiento` | `devops` |

## Flujo entre agentes

```mermaid
flowchart TD
    U([Usuario]) --> O[orquestador]
    O --> AR[analista-requisitos]
    AR -->|Especificación aclarada| AQ[arquitecto]
    AQ -->|Plan y tareas coherentes| PU[pruebas-unitarias]
    PU -->|Pruebas escritas| DA[desarrollador-angular]
    DA -->|Pruebas en verde| QA[qa]
    QA -->|Fallos| DA
    QA -->|Resultado validado| RV[revisor]
    RV -->|Rechazado| DA
    RV -->|Aprobado| DO[devops]
    DO --> DC[documentador]
    DC --> O
    O --> U
```