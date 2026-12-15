# Librería de diseño

`design.library` en `settings.json` elige la librería que `disenador-ui-ux` aplica además de `diseno-frontend`. Solo puede haber una activa y, por defecto, es `ninguna`. Las demás librerías tienen su skill en `.agents/skills/`, pero no reciben adaptadores ni se cargan.

| Valor | Skill | Uso en la fase 4 |
|---|---|---|
| `ninguna` | — | Solo `diseno-frontend`. |
| `design-taste-frontend` | [`design-taste-frontend`](../../design-taste-frontend/SKILL.md) | Criterio anti-genérico para sitios de empresa. |
| `frontend-design` | [`frontend-design`](../../frontend-design/SKILL.md) | Dirección visual distintiva y tipografía. |
| `web-design-guidelines` | [`web-design-guidelines`](../../web-design-guidelines/SKILL.md) | Revisión de la interfaz frente a las guías de diseño web. |
| `awwwards-web-design` | [`awwwards-web-design`](../../awwwards-web-design/SKILL.md) | Diseño de sitios de calidad premiada. |
| `impeccable` | [`impeccable`](../../impeccable/SKILL.md) | Diseño y revisión con sus propios agentes; ver flujo abajo. |

## Flujo con `impeccable`

- **Fase 4 (`disenador-ui-ux`):** usa `impeccable` en modo `init` o `shape` para fijar la dirección, y entrega las decisiones al `arquitecto`. Para activos raster, `impeccable-asset-producer` a partir de las maquetas aprobadas.
- **Fase 9, antes de QA:** el llamador encarga `impeccable-finish-reviewer` (solo lectura) sobre la interfaz terminada. Si hay animación, también `impeccable-motion-reviewer`. `desarrollador-angular` corrige los hallazgos materiales. Después, `impeccable-documenter` registra `DESIGN.md`. La evidencia es `evidencias\revision-diseno*.md`.
- **No se usa** `impeccable-manual-edit-applier`, que pertenece al modo live.
- Los agentes de `impeccable` no son roles de la fábrica: no figuran en `roles` ni en la tabla de agentes, y la compuerta de delegación no los bloquea con Herdr activo.
