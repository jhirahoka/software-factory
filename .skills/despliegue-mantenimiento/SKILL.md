---
name: despliegue-mantenimiento
description: Despliegue aprobado, reversión, verificación posterior, mantenimiento y documentación operativa.
---

# Skill: Despliegue y mantenimiento

Aplica estas reglas a operaciones de despliegue y mantenimiento después de una revisión aprobada.

## Despliegue

- Despliega solo tras la revisión aprobada.
- Define el plan de reversión antes de desplegar.
- Verifica el estado posterior al despliegue.
- Comunica el resultado real sin fingir éxito ante cualquier fallo.

## Mantenimiento y evidencias

- Monitorea el servicio o producto afectado.
- Corrige errores y propone mejoras dentro del alcance aprobado.
- Actualiza únicamente la documentación operativa afectada.
- Mantén Git y proyectos separados según sus skills.

Añade una evidencia nueva en `<factory-root>\.specs\<nombre-proyecto>\NNN-nombre-requerimiento\evidencias\`, solo para un requerimiento aprobado. No modifiques evidencias existentes.
