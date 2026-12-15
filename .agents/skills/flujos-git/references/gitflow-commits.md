# Gitflow y commits

`master` contiene las versiones publicadas; `develop` integra el trabajo.

| Rama | Origen | Integración |
|---|---|---|
| `feature/<nombre>` | `develop` | `develop` |
| `release/<version>` | `develop` | `master` y `develop` |
| `hotfix/<nombre>` | `master` | `master` y `develop` |

- No reescribas el historial.
- Usa `git --no-pager` y comandos no interactivos.
- Nunca incluyas secretos ni archivos no confirmados.

## Mensajes

- Usa Conventional Commits en inglés: `<tipo>(<ambito opcional>): <descripcion>`.
- Tipos habituales: `feat`, `fix`, `docs`, `refactor`, `test`, `build`, `ci` y `chore`.
- Informa cambios incompatibles con `!` o `BREAKING CHANGE:`.

## Changelog y versión

- Todo commit que cambie el comportamiento de la fábrica añade su entrada a `CHANGELOG.md` en `[Sin publicar]`.
- Un commit que cambie la versión requiere aprobación explícita del version bump antes de ejecutar `git commit`.
- Ese commit mueve `[Sin publicar]` a `[x.y.z]` con su fecha.
