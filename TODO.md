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
- [x] Antes de usar una herramienta (Claude Code: `PreToolUse`): limitar por rol (`revisor` no escribe; solo `devops` ejecuta escrituras Git, en las shells `Bash` y `PowerShell`). Frágil: las escrituras por shell son difíciles de detectar.
- [x] Probar en Copilot real el hook de límites por rol: una escritura Git de un subagente `revisor` se bloquea y la de la sesión principal se permite. El bloqueo de ediciones solo se probó con pruebas unitarias: `revisor` se niega a intentarlas.
- [x] Antes de delegar (Claude Code: `PreToolUse`, `Agent`): bloquear `arquitecto` si `spec.md` tiene preguntas abiertas, o `desarrollador-angular` sin evidencia de pruebas, con un marcador fijo en specs y evidencias.
- [x] Probar en Copilot real la compuerta de delegación: delegar en `arquitecto` sin carpeta de requerimiento se bloquea y con una spec sin preguntas abiertas se permite.

## Pendientes: coste

- [ ] Mejorar el coste de la fábrica (tokens y cuota), empezando por evaluar la delegación obligatoria del orquestador en tareas pequeñas.

## Pendientes: velocidad

- [ ] Mejorar la velocidad de la fábrica (tiempo de respuesta de agentes, delegación y hooks), midiendo primero dónde se va el tiempo.
