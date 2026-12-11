# Confirmaciones obligatorias

Commit, push y PR requieren solicitud y confirmación explícitas. Única excepción: el commit inicial al crear un repositorio nuevo no requiere confirmación adicional.

| Operación | Datos |
|---|---|
| Commit posterior al inicial | Repositorio, archivos exactos y mensaje |
| Push | Remoto, rama y commits |
| Pull request | Base, head, título y descripción |

El commit inicial de un repositorio nuevo contiene solo `README.md` y usa `docs: add initial README`.

## Commit de proyecto registrado

Al recibir `commit <nombre del proyecto>`:

1. Busca el proyecto en `<factory-root>\projects.json`.
2. Resuelve su `path`.
3. Confirma que contiene un repositorio Git.
4. Revisa estado e historial.
5. Aplica las confirmaciones antes de ejecutar `git commit`.

Nunca uses el repositorio de la fábrica para ese commit. Si el proyecto no existe o su ruta no contiene Git, informa el bloqueo y no actúes.
