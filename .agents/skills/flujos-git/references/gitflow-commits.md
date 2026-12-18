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

## Número de versión (SemVer)

Las versiones siguen [SemVer 2.0.0](https://semver.org/lang/es/): `MAJOR.MINOR.PATCH`, con prerelease `-beta.N`.

- Mientras `X.Y.Z` no esté publicada (existe `X.Y.Z-beta.N`), cualquier cambio sube solo el contador: `-beta.N` pasa a `-beta.N+1`.
- Tras publicar una versión estable, el tipo del commit decide el salto: `feat` sube MINOR; `fix`, `refactor`, `perf` y similares suben PATCH; un cambio incompatible (`!` o `BREAKING CHANGE:`) sube MAJOR (en `0.x`, MINOR). `docs`, `test`, `build`, `ci` y `chore` no suben versión por sí solos.
- Con varios commits en la versión, manda el de mayor salto.
- Un salto distinto del que corresponde se propone y se confirma con el usuario antes de aplicarlo.
