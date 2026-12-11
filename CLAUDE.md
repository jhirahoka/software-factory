# CLAUDE.md

Adaptador para Claude Code. Las instrucciones del repositorio viven en [AGENTS.md](AGENTS.md); no las dupliques aquí.

@AGENTS.md

## Particularidades de Claude Code

- `.claude/agents/` y `.claude/skills/` son adaptadores generados desde `.agents/` y `.skills/`. No los edites a mano: cambia la fuente y regénéralos con el skill [`mantenimiento-fabrica`](.skills/mantenimiento-fabrica/SKILL.md).
- Delega cada rol mediante el subagente de Claude Code con su mismo nombre (por ejemplo, `analista-requisitos` o `devops`).
- Copilot CLI está en el panel de la derecha. Localiza su terminal con `hc ls --table` (los IDs cambian entre sesiones).
- Antes de cada prueba en el panel de Copilot CLI, limpia su contexto con `/clear` o `/new`, enviado como pulsaciones (`hc keys`), no con `hc send`.
