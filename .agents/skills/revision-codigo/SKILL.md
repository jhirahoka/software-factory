---
name: revision-codigo
description: Revisión de código y seguridad en solo lectura para detectar bugs, errores de diseño y riesgos.
---

# Skill: Revisión de código

Aplica este skill en la fase 9 después de que las pruebas y la documentación de los [roles activos](../../../README.md#roles-desactivados) estén completas.

## Criterios de revisión

- Revisa bugs, lógica, diseño y seguridad.
- Confirma cumplimiento de especificación y tareas.
- Trabaja en solo lectura.
- Verifica dependencias, responsabilidades, complejidad y manejo de errores.
- Verifica que las pruebas nuevas o modificadas cumplen el skill [`unit-testing`](../unit-testing/SKILL.md); un incumplimiento es un hallazgo, no un detalle de estilo.
- Ignora detalles triviales de estilo.

## Resultado

- Aprobado: no quedan hallazgos relevantes.
- Rechazado: enumera hallazgos, evidencia y corrección esperada.

Comunica la decisión al llamador y no avances a despliegue sin aprobación.
