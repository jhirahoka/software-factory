---
name: validacion-qa
description: Validación funcional contra requisitos, planes, tareas y criterios de aceptación.
---

# Skill: Validación QA

Aplica este skill en la fase 9, después de que las pruebas estén en verde y la documentación de los [roles activos](../../../README.md#roles-desactivados) esté terminada.

## Validación

- Valida contra `spec.md`, `plan.md`, `tasks.md` y criterios de aceptación.
- Valida las pruebas de la fase 7, si la hubo, sin ampliar el alcance.
- Usa linters, builds y pruebas existentes.
- No pruebes constantes, reexports, accesores triviales ni comportamiento del framework.
- Reporta reproducción, observado y esperado.

## Resultado

- Aprobado: no quedan fallos ni validaciones pendientes.
- Rechazado: enumera fallos por prioridad y corrección esperada.

Devuelve el rechazo al responsable y no avances a despliegue.
