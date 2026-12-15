# Confirmaciones obligatorias

Commit, push y PR requieren solicitud y confirmación explícitas. La solicitud no es la confirmación: muestra los datos de la tabla y espera la respuesta antes de ejecutar `git add`, `git commit`, `git push` o `gh pr create`. Única excepción: el commit inicial al crear un repositorio nuevo no requiere confirmación adicional.

| Operación | Datos |
|---|---|
| Commit posterior al inicial | Repositorio, archivos exactos y mensaje |
| Version bump (dentro de un commit) | Versión actual y nueva, y la entrada de `CHANGELOG.md` que la acompaña |
| Push | Remoto, rama y commits |
| Pull request | Base, head, título y descripción |

El commit inicial de un repositorio nuevo contiene solo `README.md` y usa `docs: add initial README`.

Un commit que cambie la versión pide aprobación explícita del version bump, además de los archivos y el mensaje. Sin esa aprobación, el commit no incluye el cambio de versión.

Todo commit que cambie el comportamiento de la fábrica añade su entrada a `CHANGELOG.md`, en `[Sin publicar]`, dentro del mismo commit. El commit de versión mueve esa sección a `[x.y.z]` con su fecha.

## Commit de proyecto registrado

Al recibir `commit <nombre del proyecto>`:

1. Busca el proyecto en `<factory-root>\projects.json`.
2. Resuelve su `path`.
3. Confirma que contiene un repositorio Git.
4. Revisa estado e historial.
5. Aplica las confirmaciones antes de ejecutar `git commit`.

Nunca uses el repositorio de la fábrica para ese commit. Si el proyecto no existe o su ruta no contiene Git, informa el bloqueo y no actúes.

## Reporte de coste del requerimiento

Solo cuando el flujo está a la espera del commit de un requerimiento (revisión aprobada, si `revisor` está [activo](../../../../README.md#roles-desactivados), y antes de pedir su confirmación), quien prepara el commit crea el reporte desde la raíz de la fábrica con `python scripts/medir_coste.py --reporte <carpeta del requerimiento> --desde <día de inicio>`. No lo crees en otras fases ni en commits ajenos a un requerimiento.
