# Artefactos y evidencias

- Las especificaciones pertenecen a la fábrica.
- Guarda cada requerimiento aprobado en `<factory-root>\.specs\<nombre-proyecto>\NNN-nombre-requerimiento\`.
- Conserva `spec.md`, `plan.md`, `tasks.md` y `evidencias\`.
- El proyecto activo no contiene especificaciones.
- `plan.md` y `tasks.md` muestran el avance con checkboxes: `[ ]` al crearlos (`arquitecto`) y `[x]` solo cuando la verificación de la tarea o fase se cumple y su evidencia existe. Los marca el orquestador o la sesión principal al comprobar esa evidencia, no el agente que ejecuta la tarea.
- Añade solo evidencias nuevas y no modifiques las existentes. Excepción: `documentador` sí puede editar evidencias existentes.
- `spec.md` incluye la sección `## Preguntas abiertas`; cuando no quede ninguna, su único contenido es `Ninguna.`. Sin ese marcador no se delega en `arquitecto`.
- La evidencia de las pruebas unitarias se llama `evidencias\pruebas-unitarias*.md`. Sin ella no se delega en `desarrollador-angular`, salvo con `pruebas-unitarias` [desactivado](../../../../README.md#roles-desactivados).
- El encargo a esos dos roles indica la carpeta `.specs\<nombre-proyecto>\NNN-nombre-requerimiento\`.
- Cada fase aporta a `evidencias\` únicamente una evidencia nueva, como resultados de pruebas, comprobaciones, revisión o despliegue.
- El `revisor` trabaja en solo lectura: comunica su decisión al llamador, quien encarga el registro de su evidencia a un agente con permiso de escritura.
