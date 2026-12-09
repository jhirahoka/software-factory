---
name: devops
description: Reglas operativas de DevOps para Gitflow, Conventional Commits, commits confirmados, push, pull requests, creación de repositorios y registro de proyectos.
---

# Skill: DevOps y proyectos

Aplica estas reglas al administrar Git, registrar proyectos o preparar repositorios nuevos. Complementan el resumen público de `README.md`; no lo sustituyen.

## Gitflow y commits

- Usa `main` para versiones publicadas y `develop` para integrar trabajo.
- Crea `feature/<nombre>` desde `develop`; intégrala de vuelta en `develop`.
- Crea `release/<version>` desde `develop`; intégrala en `main` y `develop`.
- Crea `hotfix/<nombre>` desde `main`; intégrala en `main` y `develop`.
- No reescribas el historial con `rebase`, `amend`, `reset --hard` ni `push --force`.
- Usa `git --no-pager` y comandos no interactivos.
- Nunca incluyas secretos ni archivos no confirmados.

## Mensajes de commit

- Usa Conventional Commits en inglés: `<tipo>(<ambito opcional>): <descripcion>`.
- Tipos habituales: `feat`, `fix`, `docs`, `refactor`, `test`, `build`, `ci` y `chore`.
- Informa cambios incompatibles con `!` o `BREAKING CHANGE:` en el pie.
- Infiera el título y el ámbito de los archivos confirmados.

## Confirmaciones obligatorias

Antes de un commit posterior al inicial confirma:

1. El repositorio exacto del proyecto registrado.
2. Los archivos exactos que se incluirán.
3. El mensaje Conventional Commit exacto.

Antes de un push confirma remoto, rama y commits. Antes de un pull request confirma base, head, título y descripción.

El commit inicial de un repositorio nuevo es la excepción: no requiere confirmación adicional y contiene únicamente `README.md` con `docs: add initial README`.

## Commit de un proyecto registrado

Al recibir `commit <nombre del proyecto>`:

1. Busca la entrada por `name` en `<factory-root>\projects.json`.
2. Resuelve su `path` desde la raíz de la fábrica.
3. Confirma que existe un repositorio Git local en esa ruta.
4. No uses el repositorio de la fábrica.
5. Muestra el estado y confirma los archivos y el mensaje antes de ejecutar `git commit`.

Si el proyecto no existe o su ruta no contiene Git, informa el bloqueo y no actúes.

## Plantilla de proyecto

Usa `<factory-root>\templates\project.json` y conserva todos los campos:

| Campo | Obligatorio | Regla |
|---|---:|---|
| `name` | Sí | Identificador concreto; nunca vacío |
| `description` | No | Descripción del proyecto |
| `technologies` | No | Lista de tecnologías |
| `path` | Sí | Ruta desde la raíz de la fábrica; nunca vacía |
| `repository` | Sí | URL real o cadena vacía si no existe remoto |
| `active` | Sí | `false` por defecto |

Como máximo una entrada puede tener `active: true`. Los proyectos no necesitan agentes ni copias de las definiciones de la fábrica.

## Registrar un proyecto

- Si falta `name` o `path`, consulta al usuario y espera ambos antes de registrar.
- No inventes ninguno ni los dejes vacíos.
- Verifica el repositorio local sin modificarlo.
- Si no existe Git local, pregunta si se debe crear.
- Si no se autoriza o falla la creación, no registres el proyecto.
- Si se autoriza, pregunta si debe ser solo local o también remoto en GitHub.
- La ausencia de remoto no implica ausencia de Git local.
- No reinicialices ni modifiques repositorios existentes sin autorización.

Al crear un proyecto nuevo:

- No reemplaces el proyecto activo salvo indicación expresa.
- Si el usuario lo convierte en activo, cambia el activo anterior a `false` en la misma operación.
- Al cambiar solo `active`, conserva todos los demás campos y desmarca el anterior.
- Inicializa Gitflow con ramas locales `main` y `develop`, dejando `develop` activa.
- Si no existe `README.md`, crea uno predeterminado con nombre y descripción disponible.
- Nunca sobrescribas un README existente.
- Crea el commit inicial solo con `README.md` y el mensaje indicado.

## Crear un remoto

- Solicita y confirma propietario, nombre y visibilidad.
- Crea o confirma el remoto solo después de esa autorización.
- El push requiere una confirmación separada con remoto, rama y commits.
- Deja `repository` vacío si no existe remoto.
- Si un paso se rechaza o falla, informa el estado real sin fingir éxito.

## Consultar proyectos

Para «lista de proyectos registrados», lee `<factory-root>\projects.json` y muestra `name`, `path` y `active`. No uses `PLAN.md` ni documentos secundarios como fuente. No modifiques el archivo al responder.
