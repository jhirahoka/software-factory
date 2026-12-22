---
name: sdlc-tdd
description: Flujo operativo SDLC con TDD, fases, responsabilidades, compuertas y evidencias.
---

# SDLC con TDD

Aplica este flujo a requerimientos aprobados; las fases 1 a 3 admiten además un [borrador](../documentacion-especificaciones/references/artefactos-evidencias.md#borrador).

## Fases y compuertas

1. Requisitos
2. Especificación
3. Aclaración
4. Diseño y plan
5. Tareas
6. Análisis de coherencia
7. Pruebas unitarias
8. Implementación
9. Revisión
10. Despliegue
11. Mantenimiento

### Compuertas

Con [roles desactivados](../../../README.md#roles-desactivados), sus fases, compuertas y evidencias siguen esa tabla.

- No planifiques con preguntas abiertas.
- No ejecutes fases posteriores a la 3 sin una especificación aclarada y aprobada, sin preguntas abiertas. La especificación va en su carpeta de requerimiento ([artefactos y evidencias](../documentacion-especificaciones/references/artefactos-evidencias.md)). Si falta alguna condición, delega solo a `analista-requisitos` para levantar o aclarar requisitos; el orquestador comunica las preguntas al usuario y espera respuestas y aprobación, sin asumirlas.
- No implementes antes de las pruebas, si `pruebas-unitarias` está activo.
- En un proyecto Angular nuevo, o cuando `tasks.md` prevé un andamiaje previo a las pruebas, el andamiaje (fase 8) va antes de las pruebas en rojo (fase 7); las pruebas no se escriben sobre un proyecto inexistente. El andamiaje lo hace `desarrollador-angular`; las pruebas, `pruebas-unitarias`.
- Con `design.library` en `impeccable` y una interfaz, la revisión de diseño va antes de QA. La hacen `impeccable-finish-reviewer` (y `impeccable-motion-reviewer` si hay animación); su evidencia es `revision-diseno*.md` ([librería de diseño](../diseno-frontend/references/libreria-diseno.md)).
- No cierres una fase sin su evidencia obligatoria ni delegues la siguiente sin ella (creación de evidencias obligatoria; tabla en [reglas de evidencias](../documentacion-especificaciones/references/artefactos-evidencias.md#evidencias-obligatorias)).
- No declares éxito sin pruebas en verde.
- No pases a documentación antes de pruebas verdes.
- No despliegues sin aprobación de `revisor` ni sin las confirmaciones del usuario (la aprobación de `revisor` solo si está activo).

## Responsabilidades y artefactos

Esta tabla es la fuente de las fases por agente; la del README («Agentes») es un resumen. Si cambia un responsable, actualiza ambas.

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

Los artefactos y su ubicación de cada requerimiento están en las [reglas de evidencias](../documentacion-especificaciones/references/artefactos-evidencias.md).

## Referencias

- [Reglas de evidencias](../documentacion-especificaciones/references/artefactos-evidencias.md)
