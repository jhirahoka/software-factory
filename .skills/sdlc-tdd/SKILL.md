---
name: sdlc-tdd
description: Flujo operativo SDLC con TDD, fases, responsabilidades, compuertas y evidencias.
---

# SDLC con TDD

Aplica este flujo a requerimientos aprobados.

## Fases y compuertas

1. Requisitos
2. Especificación
3. Aclaración
4. Diseño y plan
5. Tareas
6. Coherencia
7. Pruebas unitarias
8. Implementación
9. Revisión
10. Despliegue
11. Mantenimiento

### Compuertas

- No planifiques con preguntas abiertas.
- No implementes antes de las pruebas.
- No declares éxito sin pruebas en verde.
- No pases a documentación antes de pruebas verdes.
- No despliegues sin aprobación.

## Responsabilidades y artefactos

| Agente | Fases |
|---|---|
| `analista-requisitos` | 1-3 |
| `disenador-ui-ux` | 4, si corresponde |
| `arquitecto` | 4-6 |
| `pruebas-unitarias` | 7 |
| `desarrollador-angular` | 8 |
| `documentador-codigo` y `documentador` | 8 |
| `qa` y `revisor` | 9 |
| `devops` | 10-11 |

Cada requerimiento aprobado contiene `spec.md`, `plan.md`, `tasks.md` y `evidencias\` en `.specs\<nombre-proyecto>\NNN-nombre-requerimiento\`.

## Referencias

- [Reglas de evidencias](../documentacion-especificaciones/references/artefactos-evidencias.md)
