---
name: mantenimiento-fabrica
description: Mantenimiento de la propia fábrica (agentes, skills, guías, instrucciones, README y adaptadores de plataforma) para dejarla concisa, sin duplicación, sincronizada y con el grafo de graphify actualizado. Úsalo siempre que se pida mantener, limpiar, ordenar, sincronizar o revisar la coherencia de la fábrica, regenerar adaptadores de `.claude/` o `.github/`, o tras añadir, renombrar o cambiar un agente o skill, aunque no se diga «mantenimiento».
---

# Skill: Mantenimiento de la fábrica

Se aplica a la fábrica en sí, no a los proyectos registrados. El objetivo es que un agente que cargue cualquier archivo encuentre una única versión de cada regla, sin contradicciones ni texto que no aporte.

## Alcance

| Ruta | Papel | Cómo se edita |
|---|---|---|
| `.agents/*.agent.md` | Fuente portable de cada agente | A mano |
| `.skills/*/` | Fuente portable de cada skill | A mano, salvo los externos de `skills-lock.json` |
| `.claude/agents/`, `.claude/skills/`, `.github/agents/`, `.github/skills/` | Adaptadores de plataforma | Solo regenerándolos con el script |
| `.hooks/` | Fuente portable de los hooks y sus pruebas | A mano |
| `.claude/settings.json` (clave `hooks`), `.github/hooks/` | Configuración de hooks de cada plataforma | Solo regenerándola con el script |
| `AGENTS.md`, `README.md`, `guides/`, `prompts/`, `templates/` | Instrucciones, resumen público, guías y plantillas | A mano |
| `CLAUDE.md` | Adaptador de Claude Code que importa `AGENTS.md` | A mano, solo particularidades de Claude Code |

Fuera de alcance: las evidencias de `.specs/` (no se modifican), `graphify-out/` (lo genera graphify), `node_modules/` y los proyectos registrados.

## Pasos en orden

1. **Diagnostica antes de editar.** Ejecuta `python .skills/mantenimiento-fabrica/scripts/verificar_sincronia.py` desde la raíz. Informa de adaptadores faltantes, desincronizados o huérfanos, agentes o skills que no coinciden con las tablas del README, frontmatter de agentes con campos extra y enlaces rotos. Úsalo como punto de partida y no corrijas a ciegas: un huérfano puede indicar un skill renombrado cuya fuente hay que conservar.
2. **Mantén el contenido conciso, organizado y sincronizado.** Revisa las fuentes según [criterios de contenido](references/criterios-contenido.md). Corrige primero `.agents/` y `.skills/`, y después el resto.
3. **Elimina la duplicación** y conserva las responsabilidades y el flujo. Cada regla vive en un único lugar (su responsable o su skill) y los demás la enlazan. Al mover texto, comprueba que no cambie quién hace qué ni el orden SDLC/TDD; consulta [duplicación y responsabilidades](references/duplicacion-responsabilidades.md).
4. **Usa tablas** para comparaciones, datos estructurados y estructuras repetitivas (listas de agentes, skills, opciones o ramas). Deja en prosa o listas las reglas y los pasos secuenciales.
5. **Regenera los adaptadores** con `--regenerar` cuando cambie cualquier parte de un agente (su adaptador incluye la definición completa) o el nombre o la descripción de un skill, cuando se añada una fuente o cuando cambien `claude.models` o `copilot.models` en `settings.json`. El hook de sincronía lo hace solo tras las ediciones de un agente, no tras las hechas a mano o por shell. No edites los adaptadores a mano. Borra los huérfanos solo cuando confirmes que su fuente se eliminó a propósito.
6. **Vuelve a ejecutar el script** hasta que informe «Sin problemas de sincronía».
7. **Actualiza el grafo** con `--grafo`. Solo actúa si no hay problemas y aplica el respaldo de Windows de la [guía de graphify](../../guides/graphify.md). Si graphify no está instalado, informa el bloqueo con el paso de instalación de esa guía.

## Límites

- Escribe en español. Los skills externos de `skills-lock.json` (`angular-developer`, `angular-new-app`) se actualizan desde su origen, no se reescriben.
- El mantenimiento no incluye commits, push ni PR: si el usuario los pide, siguen [`flujos-git`](../flujos-git/SKILL.md) y las confirmaciones obligatorias.
- Un cambio que altere responsabilidades, fases o compuertas ya no es mantenimiento: detente y pide confirmación al usuario.

## Informe final

Entrega una tabla breve con los archivos cambiados y el motivo de cada cambio. Incluye la salida final del script, el resultado de graphify y lo que quede pendiente o requiera decisión del usuario.
