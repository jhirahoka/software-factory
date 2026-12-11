# Tareas de la fábrica

## Completadas

- [x] Definir el flujo SDLC con TDD, sus fases y compuertas
- [x] Definir los 11 agentes (incluido el orquestador) y sus responsabilidades
- [x] Mover las reglas reutilizables a skills portables en `.skills/`
- [x] Centralizar las definiciones y generar los adaptadores de `.claude/` y `.github/`
- [x] Añadir el verificador de sincronía y generador de adaptadores `verificar_sincronia.py`
- [x] Establecer las reglas de Git: Gitflow, Conventional Commits y confirmaciones obligatorias
- [x] Añadir el registro de proyectos (`projects.json` y su plantilla)
- [x] Añadir la recogida de requisitos con plantilla y reglas de aclaración
- [x] Añadir la fase opcional de diseño UX, controlada por `settings.json`
- [x] Permitir la delegación mediante Herdr o agentes de la sesión
- [x] Añadir las reglas de uso eficiente del contexto y los tokens
- [x] Añadir las guías de Herdr, graphify y Spec Kit
- [x] Añadir el sistema de diseño Nippi
- [x] Restaurar las reglas del flujo perdidas en la última refactorización (versión 1.6.1)

## Pendientes: hooks portables

Deben ser portables: la lógica de cada uno vive en una fuente independiente de la plataforma (como `.agents/` y `.skills/`), los adaptadores de plataforma se generan desde ella sin enlaces simbólicos y debe funcionar en `Bash` y `PowerShell`. Los nombres de eventos y matchers entre paréntesis son solo la equivalencia en Claude Code.

- [x] Antes de editar (Claude Code: `PreToolUse`, `Edit|Write`): bloquear ediciones a mano en `.claude/agents`, `.claude/skills`, `.github/agents` y `.github/skills` (solo se regeneran con `verificar_sincronia.py --regenerar`).
- [x] Probar en Copilot real el hook de protección de adaptadores: una edición normal debe permitirse y una en un adaptador, bloquearse. Incluir VS Code y las ediciones con `apply_patch`.
- [x] Antes de editar (Claude Code: `PreToolUse`, `Edit|Write`): bloquear cambios a archivos existentes en `.specs/**/evidencias/`; permitir archivos nuevos.
- [x] Probar en Copilot real el hook de protección de evidencias: modificar una existente debe bloquearse y crear una nueva, permitirse.
- [x] Después de editar (Claude Code: `PostToolUse`, `Edit|Write`): tras cambiar `.agents/`, `.skills/`, `README.md` o `guides/`, ejecutar [`verificar_sincronia.py`](.skills/mantenimiento-fabrica/scripts/verificar_sincronia.py) y devolver los problemas al agente. Requiere un envoltorio que adapte el código de salida del script (1) al que espere la plataforma (en Claude Code, 2).
- [x] Probar en Copilot real el hook de comprobación de sincronía: tras una edición con problemas, el aviso por `additionalContext` debe llegar al agente.
- [x] Después de editar (Claude Code: `PostToolUse`, `Edit|Write`): validar `projects.json` (JSON válido, campos obligatorios, como máximo un `active: true`, rutas de specs existentes y `state` válido).
- [x] Probar en Copilot real el hook de validación de `projects.json`: tras una edición inválida, el aviso por `additionalContext` debe llegar al agente.
- [x] Al iniciar sesión (Claude Code: `SessionStart`): cargar en contexto `settings.json` (`herdr`, `ux-designer`) y el proyecto activo; no bloquea nada.
- [x] Probar en Copilot real el hook de inicio de sesión: el contexto debe llegar al agente una sola vez.
- [x] Antes de usar una herramienta (Claude Code: `PreToolUse`): limitar por rol (`revisor` no escribe; solo `devops` y `orquestador` ejecutan escrituras Git, en las shells `Bash` y `PowerShell`). Frágil: las escrituras por shell son difíciles de detectar.
- [x] Probar en Copilot real el hook de límites por rol: una escritura Git de un subagente `revisor` se bloquea y la de la sesión principal se permite. El bloqueo de ediciones solo se probó con pruebas unitarias: `revisor` se niega a intentarlas.
- [x] Antes de delegar (Claude Code: `PreToolUse`, `Agent`): bloquear `arquitecto` si `spec.md` tiene preguntas abiertas, o `desarrollador-angular` sin evidencia de pruebas, con un marcador fijo en specs y evidencias.
- [x] Probar en Copilot real la compuerta de delegación: delegar en `arquitecto` sin carpeta de requerimiento se bloquea y con una spec sin preguntas abiertas se permite.

## Pendientes: Herdr

- [x] Optimizar el uso de Herdr en la fábrica.
  - [x] Simplificar el arranque: un script que abra cada agente en su pestaña, con una terminal con el nombre del rol (sin IDs temporales). Con `herdr: true` siempre se usan pestañas.
  - [x] Probar en Copilot real el script de arranque: ejecutado desde Copilot en PowerShell, abre el rol en su pestaña como agente de Copilot. Probado también desde Claude Code; no se probó el equipo completo.
  - [x] Hacer configurable en `settings.json` la CLI (Claude Code o Copilot) y el modelo de cada agente.
  - [x] Probar en Herdr la CLI y el modelo por agente: abre Claude Code y Copilot con el modelo pedido, y en Claude Code el límite por rol bloquea una escritura Git del `revisor`. El script se ejecutó desde Claude Code y desde Copilot.
  - [x] Reducir tokens: esperar con `hc wait` y las notas automáticas de Herdr en lugar de sondear con `hc read`, y acortar la guía.
  - [x] Probar en Copilot real la espera sin sondeo: como llamador, abre el rol, espera con `hc wait`, envía con `hc send --wait` y recibe el informe sin leer la pantalla. Desde Claude Code también se probó `hc wait --children all`. No se probaron `--children any`, varios agentes en paralelo, un agente bloqueado ni Claude Code como agente delegado.
  - [x] Acelerar el equipo: delegar en paralelo el trabajo independiente y reutilizar los agentes vivos.
  - [x] Probar en Copilot real el paralelo y la reutilización: como llamador, abre `qa` y `revisor`, envía a ambos sin `--wait`, recibe los dos informes tras `hc wait --children all` y el script reutiliza `qa`. La prueba mostró que `/clear` y `/new` quitan el rol, y la guía ya lo prohíbe; esa regla final no se volvió a probar. No se probaron `--children any`, un agente bloqueado ni Claude Code como agente delegado.
  - [x] Cerrar el hueco de la compuerta de delegación: aplicarla también a `hc send`.
  - [x] Probar en Copilot real la compuerta con `hc send`: un envío a `arquitecto` sin carpeta de requerimiento se bloquea y con una spec sin preguntas abiertas se permite. También se bloqueó en Claude Code. `desarrollador-angular` y el mensaje de espera solo se probaron con pruebas unitarias.
  - [x] Aplicar el límite por rol en las pestañas de Copilot: como `--agent` no llega al hook, el script pasa el rol en `FACTORY_ROL`.
  - [x] Probar en Copilot real el límite por rol en pestañas: bloquea `git add --dry-run` en `qa`, lo permite en `devops` y bloquea un subagente `qa` dentro de `devops`. El bloqueo de ediciones del `revisor` solo se probó con pruebas unitarias.

## Pendientes: coste

- [x] Mejorar el coste de la fábrica (tokens y cuota), empezando por evaluar la delegación obligatoria del orquestador en tareas pequeñas.
  - [x] Medir el consumo de tokens por agente y fase, para saber dónde está el coste antes de cambiar nada.
  - [x] Evaluar la delegación obligatoria del orquestador en tareas pequeñas: en Claude Code delegar algo del tamaño de un commit cuesta unas 3 veces más que hacerlo directamente (estimación); en Copilot depende del modelo de la sesión principal. No se cambió ninguna regla.
  - [x] Recortar el contexto que carga cada sesión o agente: definiciones de agentes, skills e instrucciones. Se unieron las referencias de seis skills en su `SKILL.md` y se quitaron reglas repetidas de `AGENTS.md`; el ahorro no se ha medido.
  - [x] Probar la medición y los cambios de coste en Claude Code y en Copilot: en sesiones nuevas de ambos se cargó el skill `sdlc-tdd` y se ejecutó el informe. No se probaron los otros cinco skills.
  - [x] Decidir el modelo por rol: solo se fija en Claude Code, en `claude.models` de `settings.json` (`opus` en `arquitecto` y `revisor`, `haiku` en `devops` y los documentadores, `sonnet` en el resto); en `copilot.models` todos los roles quedan en `auto`. El efecto en el coste no se ha medido.
  - [x] Probar el modelo por rol en sesiones nuevas: en Claude Code, `devops` corrió en Haiku y `revisor` en Opus; en Copilot, con adaptadores de prueba, se respetó un `model` fijo y `auto` aun con la sesión en Sonnet, y `--model` prevaleció sobre el adaptador, por lo que se quitó `model` de `herdr`: las pestañas usan el del adaptador. En pestañas de Herdr, `devops` con Claude Code arrancó en Haiku y `revisor` con Copilot en `auto` y, en otra prueba, en `claude-haiku-5.5`. No se probaron los otros nueve roles de Claude Code ni VS Code.
  - [x] Incluir la definición de cada agente en su adaptador, para ahorrar una lectura y que no se omita: `verificar_sincronia.py` la copia ajustando los enlaces. Antes, según los registros locales (aproximado y con sesiones de prueba), el agente la leyó en 31 de 47 ejecuciones de Claude Code y en 20 de 78 de Copilot. Probado con pruebas unitarias y con `devops` en Claude Code y Copilot; no se probaron los demás roles, pestañas de Herdr ni VS Code, y el ahorro no se ha medido. El hook de sincronía regenera los adaptadores cuando un agente edita `.agents/`, `.skills/` o `settings.json` (probado en Claude Code y Copilot editando un agente); las ediciones a mano requieren `--regenerar`.

- [x] Cuando el `revisor` termine y el requerimiento esté listo para commit, añadir un resumen de coste en sus `evidencias/`, con la plantilla [`templates/reporte.md`](templates/reporte.md). Lo genera `devops` con `medir_coste.py --reporte`, en `evidencias/coste.md`; como `.specs/` está en `.gitignore`, no entra en el commit. Probado con pruebas unitarias y con `devops` en sesiones reales, una vez por caso. Con la definición solo enlazada, Claude Code no lo creó (no la leyó) y Copilot lo creó tras corregirse la sesión principal. Con la definición en el adaptador, Claude Code lo creó; Copilot no, porque la sesión principal encargó no modificar archivos. Tras añadir en `AGENTS.md` que ese encargo no prohíba escribir archivos, Copilot lo creó; esa regla no se volvió a probar en Claude Code.

## Pendientes: delegación

- [ ] Optimizar la delegación, en coste (tokens y cuota) y en velocidad, tanto con Herdr como sin él (agentes de la sesión).
  - [x] Valorar no delegarlo todo: la sesión principal y el orquestador pueden hacer sin delegar commits, push, PR, ediciones pequeñas y cambios pequeños de código (hasta 2 archivos y unas 30 líneas), según el [trabajo directo](AGENTS.md#trabajo-directo); el resto se sigue delegando y se mantienen compuertas y confirmaciones. El hook de límites por rol ya no restringe las escrituras Git del orquestador. El ahorro no se ha medido.
  - [x] Probar en Claude Code y en Copilot el trabajo directo: en ambos, un commit se preparó sin delegar, una edición pequeña se hizo directamente, la revisión fue a `revisor` y el orquestador ejecutó `git add --dry-run`. Copilot intentó `git commit` antes de pedir confirmación; tras aclarar en `flujos-git` que la solicitud no es la confirmación, preguntó primero (una prueba). No se probaron un cambio pequeño de código, push, PR, el reporte de coste en un commit directo, Herdr ni VS Code.
  - [x] Hacer que con `herdr.enabled: true` la delegación use siempre pestañas de Herdr: la [compuerta de delegación](README.md#hooks) bloquea los agentes de sesión de la fábrica, salvo `orquestador`, y en Copilot entrega ahora el motivo en su formato. El bloqueo se probó en Copilot y Claude Code, y en Copilot un encargo de revisión abrió la pestaña de `revisor`, que revisó el cambio. La compuerta no impide que la sesión haga ella misma lo que debe delegar: en una prueba Copilot revisó sin delegar. No se probó que Claude Code abra pestañas.

## Pendientes: velocidad

- [ ] Mejorar la velocidad de la fábrica (tiempo de respuesta de agentes, delegación y hooks), midiendo primero dónde se va el tiempo.
  - [ ] Medir el tiempo de los agentes, la delegación y los hooks, para saber dónde se va antes de cambiar nada.
  - [ ] Reducir el tiempo de los hooks: hoy cada uno arranca su propio proceso de Python en cada uso de herramienta que le corresponde.
  - [ ] Reducir el tiempo de delegación y de respuesta de los agentes según lo medido.
  - [ ] Probar la medición y los cambios de velocidad en Claude Code y en Copilot.
