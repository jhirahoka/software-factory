# Changelog

Todos los cambios notables de la fábrica se documentan en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).

Este historial se reconstruyó a partir de `git log`. Hasta `0.13.0-beta.9` no hay etiquetas de versión, así que las secciones agrupan los commits entre los commits de «bump» de cada versión. Las fechas son las de los commits.

## [Sin publicar]

- feat(flujo): cada agente puede repartir su tarea entre varios agentes en paralelo, sin salir de su fase.
- docs(flujo): se retira la obligación de usar una delegación nueva por fase; se puede reanudar un agente anterior.
- docs(memoria): la memoria de la fábrica pasa a `.memory/memory.md`, común a todos los CLI.
- docs(flujo): se retiran el alta de proyectos y el borrador de especificación desde la app, al eliminarse el proyecto de la app.

## [0.13.0-beta.36] - 2026-12-22

- feat(flujo): cada pregunta con `ask user` declara su tipo de aviso (`Aprobar`, `Confirmar` o `Aclarar`).
- docs(flujo): la app puede crear un borrador de especificación en fase Requisitos y dar de alta proyectos, siempre con confirmación del usuario.

## [0.13.0-beta.35] - 2026-12-21

- fix(hooks): la excepción de andamiaje de `desarrollador-angular` ya no depende de `angular.json`: se permite cuando el encargo nombra una única carpeta de requerimiento y la palabra «andamiaje», la spec no tiene preguntas abiertas, existen `plan.md` y `tasks.md` y este último prevé un andamiaje previo a las pruebas.
- docs(memoria): al entrevistar al usuario, `AskUserQuestion` con la opción recomendada primera y marcada «(Recomendado)».

## [0.13.0-beta.34] - 2026-12-20

- fix(hooks): la compuerta de delegación permite el andamiaje de `desarrollador-angular` antes de las pruebas unitarias (proyecto registrado sin `angular.json` y spec sin preguntas abiertas).

## [0.13.0-beta.33] - 2026-12-18

- feat(skills): `desarrollador-angular` aplica el skill externo `ponytail` (nivel `full`) al implementar; la especificación, el SDLC con TDD y `principios-desarrollo` mandan sobre él.
- chore(factory): el rol `pruebas-unitarias` queda activo.

## [0.13.0-beta.32] - 2026-12-18

- feat(proyectos): la fábrica ya no tiene proyecto activo; el proyecto de cada petición se identifica por su nombre o ruta en la petición o la conversación y, si no es único, se pregunta. Se retira `active` (se ignora en registros antiguos), el inicio de sesión carga todos los proyectos registrados y `coste.md` avisa de que las cifras pueden incluir consumo de otros proyectos.

## [0.13.0-beta.31] - 2026-12-17

- docs(evidencias): `plan.md` y `tasks.md` muestran el avance con texto (`Pendiente` o `Hecho`) en lugar de casillas.

## [0.13.0-beta.30] - 2026-12-17

- docs(delegacion): con agentes de la sesión, cada fase o requerimiento nuevo se encarga con una delegación nueva; la compuerta no revisa la reanudación.
- chore(proyectos): `projects.json` se versiona vacío y el registro queda local; `.gitignore` excluye `__pycache__/`.

## [0.13.0-beta.29] - 2026-12-17

- docs(delegacion): las reglas que valen con y sin Herdr pasan a `guides/delegacion.md`; `guides/herdr-equipo.md` conserva lo propio de Herdr y el bloqueo sin especificación aprobada pasa a ser una compuerta de `sdlc-tdd` y `roles.json`.

## [0.13.0-beta.28] - 2026-12-17

- fix(sincronia): `verificar_sincronia.py` falla si una tabla generada del README pierde sus marcadores.

## [0.13.0-beta.27] - 2026-12-17

- test(sincronia): `test_verificar_sincronia.py` prueba directamente la detección de enlaces internos rotos.

## [0.13.0-beta.26] - 2026-12-17

- docs(orquestador): el orquestador conserva solo las reglas de coordinación y enlaza la guía de Herdr y `AGENTS.md` para el canal, el trabajo directo, Git y los despliegues.
- test(sdlc): `test_escenario_sdlc.py` ejecuta el mismo escenario con `herdr.enabled` en false y en true y comprueba que la compuerta de delegación decide igual.

## [0.13.0-beta.25] - 2026-12-17

- docs(factory): README, AGENTS.md y el orquestador enlazan a `sdlc-tdd`, al README (roles desactivados), a `AGENTS.md` (trabajo directo), a `artefactos-evidencias.md` (ruta de `.specs`) y a `confirmaciones.md` en lugar de copiar sus reglas.

## [0.13.0-beta.24] - 2026-12-17

- docs(git): `flujos-git` define cómo se decide el salto de versión según SemVer.
- feat(roles): `verificar_sincronia.py` falla si el texto de una compuerta de `roles.json` no aparece literal en `sdlc-tdd` o se repite en otro Markdown (solo copias literales); `sdlc-tdd` reordena cuatro compuertas sin cambiar su sentido.

## [0.13.0-beta.23] - 2026-12-17

- feat(roles): `verificar_sincronia.py` genera desde `roles.json` las fases de la tabla «Agentes» y la tabla «Roles desactivados» del README (marcadores `generado:`) y falla si no coinciden; el hook de sincronía también vigila `roles.json`.

## [0.13.0-beta.22] - 2026-12-17

- refactor(roles): hooks y `medir_coste.py` leen las fases, los roles desactivables y las compuertas de `roles.json`; el catálogo mal formado bloquea la delegación.

## [0.13.0-beta.21] - 2026-12-17

- feat(roles): añadir `roles.json` con las fases, el efecto de desactivar cada rol y las compuertas, y su prueba de coherencia.

## [0.13.0-beta.20] - 2026-12-17

- docs(todo): inventariar las reglas duplicadas y asignar su dueño en `guides/inventario-reglas.md`.

## [0.13.0-beta.19] - 2026-12-17

- refactor(architect): eliminar la regla de checkboxes de avance en `plan.md` y `tasks.md`.

## [0.13.0-beta.18] - 2026-12-16

- refactor(design): renombrar el valor `ninguna` de `design.library` a `none`.
- chore(roles): reactivar `pruebas-unitarias` y `documentador-codigo` en `settings.json`.
- chore(projects): registrar el proyecto Vesper y dejarlo activo en `projects.json`.

## [0.13.0-beta.17] - 2026-12-15

- feat(design): añadir la librería `ui-ux-pro-max` y seleccionarla en `settings.json`.
- feat(roles): desactivar `pruebas-unitarias` y `documentador-codigo` en `settings.json`, y usar `opus` para `disenador-ui-ux`.
- docs(agents): evitar shells en segundo plano y ejecutar los comandos en primer plano.
- fix(hooks): reconocer `ui-ux-pro-max` como librería de diseño válida en `comun.py` y sus pruebas.
- chore(projects): registrar el proyecto BlueLine y actualizar la ruta de Nippi en `projects.json`.
- docs(prompts): sustituir el prompt de landing BlueLine por la versión con `ui-ux-pro-max`.

## [0.13.0-beta.16] - 2026-12-14

- docs(flujos-git): exigir la entrada en el changelog en cada commit que cambie la fábrica, y la aprobación explícita del version bump en los commits que cambien la versión.
- feat(design): seleccionar una librería de diseño en `settings.json` (`deb009a`).
- feat(specs): permitir a cualquier agente editar evidencias existentes (`60e7a76`).
- feat(specs): hacer obligatoria la creación de evidencias por fase (`7e3d582`).
- feat(specs): exigir checkboxes de avance en `plan.md` y `tasks.md` (`cea91ff`).
- feat(skills): añadir `design-taste-frontend` y actualizar la configuración (`872ebee`).
- feat(flujo): preparar el andamiaje Angular antes de las pruebas en rojo (`c3bbcda`).

## [0.13.0-beta.9] - 2026-12-14

- test(hooks): aplicar las convenciones de pruebas unitarias a los tests restantes (`57ebd3a`, `7a9bc0b`).
- docs(factory): alinear la versión del README (`cfdd536`).

## [0.13.0-beta.2 a 0.13.0-beta.7] - 2026-12-14

- fix(hooks): permitir a `documentador` editar evidencias existentes (`b8fb6d1`).
- docs(hooks): referencia de límites de los hooks (`136e3eb`).
- docs(factory): deduplicar reglas y actualizar la documentación del flujo (`e164b84`).
- chore(factory): ignorar `.tmp` y activar Herdr (`83ebe6e`).
- docs(factory): alinear la versión del README (`2d1397a`).
- build(factory): subir la versión a 0.13.0-beta.2 (`8d10aae`).

## [0.12.x a 0.13.0-beta.1] - 2026-12-11 a 2026-12-12

- chore(factory)!: eliminar el design-system del flujo (**cambio incompatible**, `09ec5f2`).
- refactor(factory): reubicar los skills bajo `.agents` (`f119ab3`).
- docs(factory): alinear las referencias de Gitflow con `master` (`2097d3a`).
- chore(release): versión 0.12.0-beta.2 (`4e13486`).
- fix(readme): corregir confirmaciones del diagrama de flujo y fallos de QA (`b8d2505`); corregir revisiones de «cómo empezar» (`dead52e`).
- feat(readme): documentar los adaptadores de Claude Code (`f183089`, en 0.10.0).
- chore: eliminar Spec Kit y graphify (`3625fc9`).

## [0.10.0-beta.0 a 0.12.0-beta.1] - 2026-12-11

- feat(factory): activar o desactivar roles del flujo en `settings.json` (`03334d2`).
- feat(factory): exigir pestañas de Herdr para delegar cuando está activado (`c276c18`).
- feat(factory): configurar el CLI y el modelo por agente de Herdr (`947a17d`).
- feat(factory): añadir un script que abre cada agente de Herdr en su pestaña (`760980f`).
- feat(factory): añadir el informe de uso de tokens por agente y fase (`e85d2d5`), con filtro por fechas (`86b7f69`).
- feat(factory): añadir hooks para proteger adaptadores, evidencias y registro de proyectos, limitar herramientas por rol, validar la delegación y comprobar la sincronía (`961aa81`, `9ee32a3`, `f1be001`, `02f7efe`, `4581286`, `b45db4b`, `ab56d60`).
- feat(factory): configurar el modelo por rol en `settings.json` (`57850f0`).
- feat(factory): cargar el contexto al iniciar sesión (`7fa386c`).
- feat(factory): permitir trabajo directo sin delegación (`c3cf5dd`).
- refactor(factory): centralizar definiciones de agentes y skills, y eliminar reglas repetidas (`c02e3cf`, `8050722`).
- fix(factory): restaurar reglas de flujo perdidas (`0b3a125`).

## [0.3.0-beta.2 a 0.4.1-beta.0] - 2026-12-08 a 2026-12-11

- feat(factory): añadir soporte para el diseño UX en el flujo (`89c42c2`).
- refactor(factory): reorganizar los skills y la configuración del flujo (`dceb091`, `10abad7`, `b7ac1d1`).
- feat(factory): configurar el CLI y el modelo por agente de Herdr (`947a17d`).
- fix(factory): cubrir las ediciones `apply_patch` de Copilot en los hooks (`8c5da28`).

## [0.2.0-beta.0] - 2026-12-08

- feat(factory): mejorar la captación de requerimientos (`3bc080d`).
- docs(factory): aclarar la coordinación de agentes y el uso de contexto (`cd8649f`).

## [0.1.0-beta.0] - 2026-12-06 a 2026-12-08

- chore(factory): definir el flujo SDLC y los agentes de Copilot (`c4f3859`).
- chore(agents): configurar los modelos de los agentes (`9c5d562`).
- docs(herdr): añadir la guía de arranque del equipo (`f5dc316`).
- docs(agents): añadir el agente documentador de código (`d45f247`).
