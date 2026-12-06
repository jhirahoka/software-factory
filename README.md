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