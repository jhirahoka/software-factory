---
name: devops
description: Reglas operativas de DevOps para Gitflow, Conventional Commits, commits confirmados, push, pull requests, creación de repositorios y registro de proyectos.
---

# Skill: DevOps y proyectos

Aplica estas reglas al administrar Git, repositorios, proyectos registrados y operaciones. Complementan el [README](../../../README.md#control-de-versiones); no lo sustituyen.

## Gitflow y commits

`main` contiene las versiones publicadas; `develop` integra el trabajo.

| Rama | Origen | Integración |
|---|---|---|
| `feature/<nombre>` | `develop` | `develop` |
| `release/<version>` | `develop` | `main` y `develop` |
| `hotfix/<nombre>` | `main` | `main` y `develop` |

- No reescribas el historial con `rebase`, `amend`, `reset --hard` ni `push --force`.
- Usa `git --no-pager` y comandos no interactivos.
- Nunca incluyas secretos ni archivos no confirmados por el usuario.

## Mensajes de commit

- Usa Conventional Commits en inglés: `<tipo>(<ambito opcional>): <descripcion>`.
- Tipos habituales: `feat`, `fix`, `docs`, `refactor`, `test`, `build`, `ci` y `chore`.
- Informa cambios incompatibles con `!` o `BREAKING CHANGE:` en el pie.
- Infiere el título y el ámbito de los diffs de los archivos que se incluirán.

## Confirmaciones obligatorias

Commit, push y PR requieren solicitud y confirmación explícitas del usuario antes de ejecutarlos:

| Operación | Datos que confirmar |
|---|---|
| Commit posterior al inicial | Repositorio exacto del proyecto registrado, archivos exactos y mensaje Conventional Commit exacto |
| Push | Remoto, rama y commits; confirmación separada de la creación del remoto |
| Pull request | Base, head, título y descripción |

Única excepción: el commit inicial al crear un repositorio nuevo no requiere confirmación adicional y contiene solo `README.md`, con `docs: add initial README`.

## Commit de un proyecto registrado

Al recibir `commit <nombre del proyecto>`:

1. Busca la entrada por `name` en `<factory-root>\projects.json`.
2. Resuelve su `path` desde la raíz de la fábrica.
3. Confirma que existe un repositorio Git local en esa ruta.
4. Revisa estado e historial y muestra el estado; aplica las confirmaciones anteriores antes de ejecutar `git commit`.

Nunca uses el repositorio de la fábrica para ese commit. Si el proyecto no existe o su ruta no contiene Git, informa el bloqueo y no actúes.

## Plantilla de proyecto

Usa `<factory-root>\templates\project.json` y conserva todos los campos:

| Campo | Obligatorio | Regla |
|---|---:|---|
| `name` | Sí | Identificador concreto; nunca vacío |
| `description` | No | Descripción del proyecto |
| `technologies` | No | Lista de tecnologías |
| `design-system` | No | Referencia opcional al sistema de diseño; cadena vacía si no está configurado |
| `path` | Sí | Ruta desde la raíz de la fábrica; nunca vacía |
| `repository` | Sí | URL real o cadena vacía si no existe remoto |
| `active` | Sí | `false` por defecto |

Como máximo una entrada puede tener `active: true`. Los proyectos no necesitan agentes ni copias de las definiciones de la fábrica.

## Registrar un proyecto

1. Si falta `name` o `path`, consulta y espera ambos; no los inventes ni los dejes vacíos.
2. Verifica el repositorio local sin modificarlo. La ausencia de remoto no implica ausencia de Git local.
3. Si no existe Git local, solicita autorización para crearlo y, si se autoriza, pregunta si será solo local o también remoto en GitHub. Si se rechaza o falla la creación local, no registres el proyecto.
4. Registra la entrada con la plantilla. No reinicialices ni modifiques repositorios existentes sin autorización.

Al crear un repositorio nuevo:

- Inicializa Gitflow con ramas locales `main` y `develop`, dejando `develop` activa.
- Crea `README.md` con nombre y descripción disponible solo si no existe; nunca lo sobrescribas.
- Crea el commit inicial según la excepción de [Confirmaciones obligatorias](#confirmaciones-obligatorias).

No reemplaces el proyecto activo salvo indicación expresa. Si el usuario activa otro proyecto, desmarca el anterior en la misma operación. Al cambiar solo `active`, conserva todos los demás campos.

## Crear un remoto

- Solicita y confirma propietario, nombre y visibilidad antes de crear o confirmar el remoto.
- Para publicar, aplica la confirmación separada de push indicada arriba.
- Deja `repository` vacío si no existe remoto.
- Si un paso se rechaza o falla, informa el estado real sin fingir éxito.

## Consultar proyectos

Para «lista de proyectos registrados», lee `<factory-root>\projects.json` y muestra `name`, `path` y `active`. No uses `PLAN.md` ni documentos secundarios como fuente. No modifiques el archivo al responder.

## Despliegue y mantenimiento

- Despliega solo tras la revisión aprobada, con plan de reversión y verificación posterior.
- Monitorea, corrige errores, propone mejoras y actualiza la documentación operativa.
- Añade una evidencia nueva de la operación en `<factory-root>\.specs\NNN-nombre\evidencias\`, sin modificar las existentes y solo para un requerimiento aprobado, según el [skill de documentación y especificaciones](../documentacion-especificaciones/SKILL.md#ubicación-de-artefactos-y-evidencias).
