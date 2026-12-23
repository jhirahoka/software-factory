# Memoria

Memoria de la fábrica, para cualquier agente y CLI (referenciada desde [AGENTS.md](../AGENTS.md#memoria)). Solo guarda aquí lo que no esté ya en AGENTS.md; cada entrada lleva fecha.

## Interacción con el usuario

- **Notificar cuando se necesita atención**: enviar `PushNotification` justo antes de cada pregunta, aprobación, confirmación o bloqueo; el usuario se aleja y sigue desde otro dispositivo. Un resultado «terminal is active / not sent» es válido. Las preguntas van con `AskUserQuestion` (regla en AGENTS.md). (2026-12-20)
- **Sin monitoreo de consumo**: no monitorear ni informar consumo de tokens/cuota, ni pausar para preguntar por ello. Las demás aprobaciones y notificaciones siguen vigentes. (2026-12-20)

- **Entrevistas**: cuando el usuario pida que lo entrevisten, usar `AskUserQuestion` con la opción recomendada primera y marcada «(Recomendado)», con una frase del porqué. (2026-12-20)

- **Tablas de coste**: columnas `Modelo | Tokens usados | Porcentaje | Precio API | % del precio`, con fila Total; cifras como `75,1 M`, `62,0 %`, `US$21,13`. Modelos sin número de versión (`Sonnet`, no `Sonnet 5.6`) y sin filas con consumo 0. (2026-12-21)

## Flujo de trabajo

- **Actualizar casillas de `TODO.md`**: al trabajar un ítem, marcarlo `[x]` en cuanto esté hecho y verificado; dejar `[ ]` lo no terminado. Mientras se trabaja, marcarlo con 🚧 tras la casilla (`- [ ] 🚧 …`) y quitarlo al tildar. Los cambios de la fábrica se prueban con Claude Code y Copilot; tras un ítem de funcionalidad, añadir una línea tildada «Probar en Copilot real …» indicando qué se probó y qué no. (2026-12-11)

## Herdr y Copilot

- **Herdr, no `wt`**: nunca abrir ventanas de Windows Terminal; usar `hc run --bg --name <n> --cwd <dir> ...` en Herdr, aunque `herdr.enabled` sea false. Para prompts multilínea a `copilot -i`, quitar comillas dobles y saltos de línea del archivo (PS 5.1 parte los argumentos) y mantener las rutas de scripts sin espacios (`C:\bl`). (2026-12-15)
- **Probar Copilot en el panel visible**: ejecutar las pruebas de Copilot CLI en el panel junto a Claude Code, no con `copilot -p` headless; su lado varía, ubicarlo con `hc ls --table`. El panel puede estar en modo Allow All: evitar commits reales en pruebas que puedan dispararlos. (2026-12-11)
- **Cuota de Copilot no es problema**: no avisar del uso del plan ni frenar pruebas por eso; el usuario tiene presupuesto habilitado. (2026-12-11)
- **Conducir Copilot con `hc`** (hooks):
  - `hc send` envuelve el texto en etiquetas `<hc>`, así que los slash commands llegan como chat. Para una sesión nueva (recarga hooks) escribirlo desde PowerShell: `hc keys <t> / n e w enter`; Git Bash convierte `/` en una ruta.
  - Copilot también ejecuta los hooks de `.claude/settings*.json` vía PowerShell: `$CLAUDE_PROJECT_DIR` queda vacío, así que un comando `python "$CLAUDE_PROJECT_DIR/..."` sale con 2 y deniega la herramienta. Usar la forma `python -c` + `os.environ` de `.claude/settings.json`. Conserva los hooks viejos hasta `/new`.
  - Las llamadas exactas y denegaciones están en `~/.copilot/session-state/<id>/events.jsonl`; consultarlo si el resumen del modelo es ambiguo.
- **App de Herdr**: docs de la UI en `~/.config/herdr-app/AGENTS.md`. El layout `custom-herdr` usa los clones `git-panel-contrast` (pastilla legible de rama activa, `ink.js`) y `tabs-names-contrast`; los clones no reciben actualizaciones de Herdr. Los `colors` por bloque de un layout no llegaron al `theme()` de un mod. Ejecutar `herdr-app shot` desde Git Bash (PowerShell no espera); los píxeles transparentes se ven blancos, componer el PNG sobre un color oscuro. (2026-12-12)

## Nippi

- **«Ficha del proyecto X»**: es un artboard del canvas de claude.ai Design «Nippi: Web» (slug 03306d87-672a-4252-8d88-56089d9a24a2): `project/SecondBrain.dc.html`, `project/Origami.dc.html`, `project/BlueLine.dc.html`, etc. Cada uno es bilingüe (pares `<span class="es">` / `<span class="en">`). «Está en herdr» solo indica dónde vive el código. Ir directo a ese archivo y actualizarlo según el estado actual del proyecto (repo, README, skills). (2026-12-18)
- **Look de cuaderno cuadriculado**: al usuario le gusta el fondo de cuadrícula del diseño claro de Nippi; mantenerlo y no proponer quitarlo ni reducirlo. (2026-12-18)
