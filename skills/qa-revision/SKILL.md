---
name: qa-revision
description: Validación funcional y revisión de código y seguridad; aplica criterios de aceptación, reporta hallazgos y aprueba o rechaza cambios en la fase 9.
---

# QA y revisión

Aplica este skill en la fase 9, después de que las pruebas estén en verde y la documentación esté terminada.

## QA

- Valida el resultado contra `spec.md`, `plan.md`, `tasks.md` y sus criterios de aceptación.
- Valida las pruebas escritas en la fase 7; no sustituyas esa fase ni amplíes el alcance.
- Usa los linters, builds y pruebas existentes.
- No pruebes constantes, reexports, accesores triviales ni comportamiento del framework.
- Reporta cada fallo con pasos de reproducción claros, resultado observado y resultado esperado.
- No declares aprobado si falta una validación o si existe un fallo sin resolución.

## Revisión

- Revisa bugs, errores de lógica, fallos de diseño y riesgos de seguridad.
- Confirma que el cambio cumple especificación y tareas.
- Trabaja en solo lectura; no modifiques código ni crees commits.
- Verifica [los principios de desarrollo](../principios-desarrollo/SKILL.md):
  - dependencias entre capas;
  - responsabilidades y dependencias;
  - complejidad innecesaria;
  - nombres, funciones y manejo de errores.
- Ignora detalles triviales de estilo.
- Reporta hallazgos concretos y accionables.

## Resultado

Entrega una decisión explícita:

- **Aprobado:** no quedan fallos ni hallazgos relevantes y las verificaciones necesarias están completas.
- **Rechazado:** enumera los hallazgos por prioridad, la evidencia observada y la corrección esperada.

Devuelve el rechazo al responsable original. No avances a despliegue hasta obtener aprobación.
