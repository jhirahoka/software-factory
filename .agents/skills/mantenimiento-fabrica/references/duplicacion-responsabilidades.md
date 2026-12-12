# Duplicación y responsabilidades

## Dónde vive cada regla

| Tipo de regla | Lugar único | Los demás… |
|---|---|---|
| Qué hace y qué no hace un rol | `.agents/<rol>.agent.md` | enlazan al agente |
| Procedimiento reutilizable por varios roles | `.agents/skills/<skill>/` | enlazan al skill |
| Fases, compuertas y evidencias | [`sdlc-tdd`](../../sdlc-tdd/SKILL.md) | resumen en el README y enlace |
| Reparto de la documentación | README, «Reparto de la documentación» | enlazan esa sección |
| Pasos operativos de una herramienta | `guides/` | enlazan la guía |
| Configuración (`herdr`, `roles` y efectos de un rol desactivado) | README, «Configuración de la fábrica» | enlazan esa sección |

## Al eliminar un duplicado

1. Elige como copia canónica la del lugar indicado en la tabla.
2. Combina en ella la información que solo esté en la otra copia, si sigue siendo válida.
3. Sustituye la otra copia por un enlace y una frase que diga cuándo consultarla.
4. Comprueba que el agente que dependía del texto sigue teniendo el enlace en su lista de skills obligatorios.

## Señales de que el cambio no es solo mantenimiento

- Un agente gana o pierde una responsabilidad o una fase.
- Cambia el orden de las fases o de los responsables (por ejemplo, `documentador-codigo` antes que `documentador`).
- Se relaja una compuerta, una aprobación obligatoria o una confirmación de Git.

En esos casos describe la contradicción encontrada y las opciones posibles, y espera a que el usuario decida.
