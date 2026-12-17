# TODO

## Plan: una sola fuente por regla

Problema: las reglas de flujo, roles y Herdr están escritas en varios archivos (README, AGENTS.md, orquestador, guía de Herdr) y pueden contradecirse.

Objetivo: mantener la fábrica fácil de leer y de mantener, dando a cada regla una única fuente de verdad. La fábrica debe funcionar tanto con pestañas de Herdr (`herdr.enabled: true`) como sin ellas (`herdr.enabled: false`, delegación mediante agentes de la sesión), y las mismas reglas deben aplicarse en ambos modos.

- [x] Inventariar las reglas duplicadas y asignar un dueño a cada una (`sdlc-tdd`, `flujos-git`, `guides/herdr-equipo.md`, catálogo de roles).
- [x] Crear `roles.json` con roles, fase de cada uno, compuertas y roles desactivados.
- [x] Hacer que los hooks y `despertar_equipo.py` lean `roles.json` (o `settings.json` para la parte configurable).
- [x] Generar desde `roles.json` las tablas del README que se desvían con facilidad (roles, roles desactivados).
- [x] Ampliar `comprobar_sincronia.py` para fallar si una tabla no coincide con el catálogo, si el texto de una compuerta tiene dos dueños (solo copias literales, no paráfrasis) o si un enlace interno no existe.
- [x] Sustituir en README, AGENTS.md y orquestador las copias por enlaces al dueño.
- [x] Reducir las instrucciones del orquestador a las reglas de coordinación; el resto se enlaza.
- [x] Añadir tests en `.hooks/tests` y `scripts/tests` para la sincronía y la lectura de `roles.json`.
- [x] Probar el primer paso con la tabla de roles desactivados antes de extender el patrón al canal de Herdr (detecta y regenera la deriva; los hooks y `despertar_equipo.py` respetan los roles desactivados; se cerró el hueco de los marcadores borrados).
- [x] Separar las reglas específicas del canal Herdr de las que valen en ambos modos, y dejar las compartidas en un solo lugar (`guides/delegacion.md`).
- [x] Hacer que `roles.json` y las compuertas funcionen también con `herdr.enabled: false`, para que la delegación con agentes de la sesión siga las mismas fases.
- [x] Añadir una prueba que ejecute el mismo escenario SDLC en ambos modos y compruebe las compuertas de delegación y el canal (`.hooks/tests/test_escenario_sdlc.py`, más una delegación real a `arquitecto` en cada modo).
- [ ] Probar en ambos modos un recorrido SDLC completo (fases y aprobaciones del usuario) con un requerimiento mínimo real.
- [x] Actualizar la tabla del README sobre canales de delegación para que la regla figure una sola vez para ambos modos.