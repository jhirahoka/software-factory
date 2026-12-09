---
name: documentacion-especificaciones
description: Procedimiento para redactar y mantener especificaciones, documentación de código, documentación general y guías. Cárgalo al trabajar en cualquiera de estas tareas.
---

# Skill: Documentación y especificaciones

Aplica este procedimiento junto con las responsabilidades del agente y el [flujo SDLC/TDD](../../../README.md#flujo-sdlc-con-tdd). No sustituye las instrucciones compartidas del repositorio.

## Responsabilidades y reparto

| Agente | Documentación y secuencia |
|---|---|
| `analista-requisitos` | Recopila, aclara y redacta `spec.md` (el qué y el porqué, no la solución técnica) y las aclaraciones dentro de `.specs\`. |
| `arquitecto` | Integra las decisiones de diseño y redacta `plan.md` y `tasks.md`. |
| `documentador-codigo` | Tras las pruebas en verde: JSDoc/TSDoc, comentarios de lógica no obvia, arquitectura y módulos, y ejemplos de uso del código. No corrige código. |
| `documentador` | Después de `documentador-codigo`: `README.md`, documentación general y guías de uso. No modifica JSDoc/TSDoc ni documentación operativa. |
| `devops` | Documentación operativa, despliegue, reversión y Git. |

`documentador-codigo` y `documentador` terminan antes de QA. El desarrollador no escribe documentación ligada al código. Cada responsable enlaza la documentación de otros roles en lugar de copiarla.

## Aclarar y validar un requerimiento

Ante una solicitud de un nuevo requerimiento:

1. Consulta `<factory-root>\templates\requirement.json` y valida la información recibida.
2. Exige un `objective` y un `scope.in_scope` concretos y no vacíos. No inventes datos ni consideres que completar la plantilla equivale a aprobar el requerimiento.
3. Pregunta solo por los campos faltantes o ambiguos y espera las respuestas. `scope.out_of_scope`, `acceptance_criteria` y `constraints` pueden quedar vacíos si el usuario confirma que están pendientes o no aplican.
4. Antes de cerrar la aclaración o planificar, resuelve las preguntas abiertas y define criterios de aceptación pendientes de forma verificable.

Si una especificación existente contiene preguntas abiertas, consúltalas al usuario y espera respuesta; no avances a planificación.

## Ubicación de artefactos y evidencias

- Trabaja desde la fábrica sobre la carpeta del proyecto activo: el código y los demás cambios pertenecen al proyecto; las especificaciones pertenecen a la fábrica.
- Guarda cada requerimiento aprobado en `<factory-root>\.specs\NNN-nombre\`, usando siempre la ruta absoluta desde la raíz de la fábrica. Cada carpeta contiene `spec.md`, `plan.md`, `tasks.md` y `evidencias\`.
- `analista-requisitos` crea `spec.md`; `arquitecto`, `plan.md` y `tasks.md`. Antes de ejecutar comandos desde el proyecto, el orquestador comunica al agente la ruta absoluta del requerimiento en la fábrica.
- Añade solo evidencias nuevas dentro de la carpeta del requerimiento. No crees especificaciones o evidencias sin un requerimiento aprobado, no modifiques evidencias existentes y nunca guardes especificaciones dentro del proyecto activo.
- El `revisor` es de solo lectura: comunica su decisión al llamador, quien encarga guardar su evidencia a un agente con permiso de escritura.
