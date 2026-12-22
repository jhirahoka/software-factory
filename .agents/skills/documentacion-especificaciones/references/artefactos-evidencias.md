# Artefactos y evidencias

- Las especificaciones pertenecen a la fábrica.
- Guarda cada requerimiento aprobado en `<factory-root>\.specs\<nombre-proyecto>\NNN-nombre-requerimiento\` (ruta absoluta), donde `<nombre-proyecto>` es el `name` del proyecto identificado según [Proyecto de cada petición](../../gestion-proyectos/references/registro.md#proyecto-de-cada-petición). Quien delega la comunica al agente antes de que ejecute comandos desde el proyecto.
- Conserva `spec.md`, `plan.md`, `tasks.md` y `evidencias\`.
- Los proyectos no contienen especificaciones.
- <a id="borrador"></a>**Borrador:** la app de la fábrica puede crear, con confirmación del usuario, un `spec.md` en borrador (y su carpeta `referencias\`) en fase Requisitos. No está aprobado, no lleva evidencias y siempre tiene preguntas abiertas; `analista-requisitos` lo completa en la misma carpeta.
- `plan.md` y `tasks.md` muestran el avance con texto, sin casillas: `Pendiente` al crearlos (`arquitecto`) y `Hecho` solo cuando la verificación de la tarea o fase se cumple y su evidencia existe. Lo cambia el orquestador o la sesión principal al comprobar esa evidencia, no el agente que ejecuta la tarea.
- Cualquier agente puede editar las evidencias existentes; no hay protección automática.
- `spec.md` incluye la sección `## Preguntas abiertas`; cuando no quede ninguna, su único contenido es `Ninguna.`. Sin ese marcador no se delega en `arquitecto`.
- La evidencia de las pruebas unitarias se llama `evidencias\pruebas-unitarias*.md`. Sin ella no se delega en `desarrollador-angular`, salvo con `pruebas-unitarias` [desactivado](../../../../README.md#roles-desactivados).
- El encargo a esos dos roles indica la carpeta `.specs\<nombre-proyecto>\NNN-nombre-requerimiento\`.
- La creación de evidencias es obligatoria: cada fase ejecutada de un requerimiento aprobado añade a `evidencias\` su evidencia nueva de la [tabla](#evidencias-obligatorias). Sin ella la fase no está cerrada y no se delega la siguiente.
- El `revisor` trabaja en solo lectura: comunica su decisión al llamador, quien encarga el registro de su evidencia a un agente con permiso de escritura.

## Evidencias obligatorias

| Fase | Evidencia obligatoria | Responsable del registro |
|---|---|---|
| 7. Pruebas unitarias | `evidencias\pruebas-unitarias*.md` | `pruebas-unitarias` |
| 8. Implementación | `evidencias\implementacion*.md` | `desarrollador-angular` |
| 8. Documentación | `evidencias\documentacion*.md` | `documentador-codigo` y/o `documentador`, según lo que documenten |
| 9. Revisión | `evidencias\revision*.md` | El llamador, con el dictamen del `revisor` |
| 9. Revisión de diseño (solo con `impeccable`) | `evidencias\revision-diseno*.md` | El llamador, con el dictamen de `impeccable-finish-reviewer` |
| 9. QA | `evidencias\qa*.md` | `qa` |
| 10. Despliegue (si lo hay) | `evidencias\despliegue*.md` | `devops` |
| Commit del requerimiento | `evidencias\coste.md` | Quien prepara el commit, según [flujos Git](../../flujos-git/references/confirmaciones.md#reporte-de-coste-del-requerimiento) |

Las correcciones añaden una evidencia nueva con sufijo `-correccion`, sin tocar la anterior.
