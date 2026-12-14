# Criterios de contenido

Cada línea de un agente, skill o guía se carga en el contexto de quien la usa, así que debe justificar su coste.

| Señal | Acción |
|---|---|
| Frase que repite el título o explica lo evidente | Eliminar |
| Regla con «siempre/nunca» sin motivo | Añadir el porqué en una frase o eliminarla |
| `SKILL.md` que crece con detalle de un caso | Mover el detalle a `references/` y enlazarlo |
| Lista de elementos con los mismos atributos | Convertir en tabla |
| Pasos que dependen del orden | Lista numerada |
| Nombre, ruta o fase que difiere entre archivos | Unificar con la fuente (`.agents/`, `.agents/skills/`, README) |
| Enlace a sección o archivo inexistente | Corregir la ruta relativa desde el archivo que enlaza |
| Frontmatter de un agente con más campos que `name` y `description` | Dejar solo esos dos, como exige el README (los skills pueden llevar `license` u otros campos) |

## Sincronización

- La descripción del frontmatter de cada fuente es la que se propaga a los adaptadores; edítala en la fuente.
- La tabla de agentes y la de «Skills operativos» del README deben listar exactamente lo que existe en `.agents/` y `.agents/skills/`.
- `AGENTS.md` resume y enlaza; si una regla aparece desarrollada allí y en un skill, conserva la del skill.
- Si cambia el flujo o un responsable, actualiza juntos README, `AGENTS.md`, el agente afectado y el skill afectado.
