# Inventario de reglas duplicadas

Documento de trabajo del plan «una sola fuente por regla» de [`TODO.md`](../TODO.md). Lista cada regla repetida, dónde está y qué archivo debe ser su dueño. Las tareas siguientes sustituyen las copias por enlaces o por tablas generadas; este documento puede borrarse al terminar el plan.

| Regla | Copias actuales | Dueño propuesto | Acción posterior |
|---|---|---|---|
| Fases por agente | [README «Agentes»](../README.md#agentes) y «Flujo SDLC con TDD»; [`sdlc-tdd`](../.agents/skills/sdlc-tdd/SKILL.md) «Responsabilidades»; descripciones de `.agents/*.agent.md` | `roles.json` (por crear); `sdlc-tdd` mientras tanto | Hecho: la tabla del README se genera desde `roles.json`; falta que el skill la enlace |
| Roles desactivados y efecto sobre su fase | [README «Roles desactivados»](../README.md#roles-desactivados); compuertas de `sdlc-tdd`; [AGENTS.md](../AGENTS.md); [orquestador](../.agents/orquestador.agent.md); hooks `compuerta_delegacion.py` y `cargar_contexto.py`; `scripts/despertar_equipo.py` | `roles.json` para los datos y README para la explicación | Hecho: hooks, script, tabla del README, AGENTS.md y orquestador |
| Compuertas SDLC/TDD | `sdlc-tdd` «Compuertas»; resumen en AGENTS.md; «Conserva…» y «Bloqueo sin especificación» de la guía de Herdr; orquestador | `sdlc-tdd` | Hecho: AGENTS.md, orquestador y guía de Herdr |
| Elección de canal (Herdr o sesión) | README «Configuración» y «Ejecución de agentes en Herdr»; [guía de Herdr §1](herdr-equipo.md#1-inspección-antes-de-delegar); orquestador; hook `compuerta_delegacion.py` | [`delegacion.md`](delegacion.md) la regla común; guía de Herdr el procedimiento propio | Hecho salvo la tabla del README |
| Trabajo directo | [AGENTS.md «Trabajo directo»](../AGENTS.md#trabajo-directo); orquestador; README «Agentes» | AGENTS.md | Hecho: README y orquestador enlazan |
| Confirmaciones y control de versiones | README «Control de versiones»; [`flujos-git`](../.agents/skills/flujos-git/SKILL.md) y su `confirmaciones.md`; guía de Herdr | `flujos-git` | Hecho en el orquestador; el README conserva su resumen con enlace |
| Ruta de especificaciones (`<factory-root>\.specs\…`) | README «Contexto de trabajo»; AGENTS.md; orquestador; `delegacion.md` «Instrucciones iniciales» y compuerta de `sdlc-tdd` | [`documentacion-especificaciones`](../.agents/skills/documentacion-especificaciones/SKILL.md) | Hecho en README, AGENTS.md, orquestador y guías |
| Reparto de la documentación | [README «Reparto de la documentación»](../README.md#reparto-de-la-documentación); AGENTS.md; `sdlc-tdd` | `documentacion-especificaciones` | README conserva la tabla; los demás enlazan |
| Preguntas con `ask user` y su tipo de aviso | AGENTS.md; README «Preguntas al usuario» | AGENTS.md | README ya enlaza; mantener así |

## Notas

- Los agentes de `.agents/` mencionan `.specs`, el trabajo directo o `herdr.enabled` entre 1 y 8 veces cada uno; el orquestador concentra la mayoría y es el primero que debe reducirse.
- Una tabla generada cuenta como una sola fuente: el dueño es el archivo de datos, no el README.
- Mientras `roles.json` no exista, `sdlc-tdd` sigue siendo la fuente de las fases por agente.
