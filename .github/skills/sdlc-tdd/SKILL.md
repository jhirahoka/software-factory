---
name: sdlc-tdd
description: Flujo operativo SDLC con TDD, fases, responsabilidades, dependencias, compuertas y manejo de evidencias. Úsalo al coordinar o ejecutar cualquier fase del desarrollo.
---

# SDLC con TDD

Aplica este flujo a requerimientos aprobados. Las especificaciones son artefactos de la fábrica; el código y demás cambios pertenecen al proyecto activo.

## Fases

1. **Requisitos:** recopilar y priorizar necesidades y definir alcance.
2. **Especificación:** describir el qué y el porqué, con historias y criterios de aceptación.
3. **Aclaración:** resolver ambigüedades y preguntas abiertas.
4. **Diseño y plan:** si el alcance tiene interfaz y `settings.json` contiene `"ux-designer": true`, `disenador-ui-ux` define la experiencia y entrega sus decisiones al arquitecto; en caso contrario, el arquitecto procede directamente con arquitectura, tecnologías, datos e interfaces.
5. **Tareas:** dividir el plan en tareas pequeñas, ordenadas, con dependencias y verificables.
6. **Coherencia:** comprobar que especificación, plan y tareas no tengan contradicciones ni huecos.
7. **Pruebas unitarias:** escribir primero las pruebas del comportamiento esperado y confirmar que fallan por el motivo correcto.
8. **Implementación:** escribir el mínimo código necesario hasta que las pruebas pasen; después documentar código y documentación general antes de QA.
9. **Revisión:** validar comportamiento, código, pruebas y seguridad; corregir hallazgos y obtener aprobación.
10. **Despliegue:** desplegar solo después de la aprobación, con reversión y verificación posterior.
11. **Mantenimiento:** monitorear y corregir; actualizar solo la documentación de código y operativa afectada.

## Compuertas

- No planifiques mientras existan preguntas abiertas o criterios de aceptación pendientes.
- No implementes antes de escribir pruebas unitarias.
- No declares éxito si las pruebas no están en verde.
- No documentes implementación antes de que las pruebas estén en verde.
- No pases a despliegue sin aprobación de revisión.
- Si una fase falla, devuelve la corrección al agente responsable y no avances hasta resolverla.

## Responsabilidades

| Agente | Fases y artefactos |
|---|---|
| `analista-requisitos` | 1-3; `spec.md` |
| `disenador-ui-ux` | 4 (UX/UI), solo si `settings.json` contiene `"ux-designer": true` y el alcance incluye interfaz |
| `arquitecto` | 4-6; `plan.md`, `tasks.md` |
| `pruebas-unitarias` | 7 |
| `desarrollador-angular` | 8 (implementación) |
| `documentador-codigo`, luego `documentador` | 8 (documentación, antes de QA) |
| `qa` y `revisor` | 9 |
| `devops` | 10-11 |

## Artefactos

Guarda cada requerimiento aprobado en `<factory-root>\.specs\NNN-nombre\`, con ruta absoluta:

- `spec.md`: requisitos, alcance y criterios de aceptación.
- `plan.md`: arquitectura y decisiones técnicas.
- `tasks.md`: tareas, dependencias y verificación.
- `evidencias\`: solo una evidencia nueva por fase completada.

No crees especificaciones ni evidencias sin requerimiento aprobado. No modifiques evidencias existentes. No uses una ruta dentro del proyecto activo para especificaciones o evidencias.

Antes de ejecutar desde el proyecto, comunica al agente la ruta absoluta del requerimiento de la fábrica.

El `revisor` opera en solo lectura. Comunica su decisión al llamador, quien encarga el registro de la evidencia a un agente con permisos de escritura.
