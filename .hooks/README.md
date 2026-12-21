# Hooks de la fábrica

Resumen público en el [README de la fábrica](../README.md#hooks). Este documento recoge los detalles y límites de cada hook; la lógica vive en los `.py` de esta carpeta y las pruebas en `tests/`.

## Límites por hook

### `limitar_por_rol.py`

Antes de usar una herramienta: en un subagente o pestaña de Herdr de un rol de `.agents\`, solo `devops` y `orquestador` ejecutan escrituras Git (`add`, `commit`, `push`, etc. y `gh pr create` o `merge`) y `revisor` no edita archivos. No restringe la sesión principal sin rol ni los agentes genéricos.

- Solo reconoce esos comandos: no detecta otras escrituras por shell ni alias.
- En Copilot depende de `agentType` (subagentes), un campo que envía pero no documenta, o de `FACTORY_ROL` (pestañas abiertas con `despertar_equipo.py`).

### `compuerta_delegacion.py`

- Antes de delegar: bloquea los roles desactivados y, si la configuración de `roles` no es válida, todos los de `.agents\` salvo `orquestador`.
- Con `herdr.enabled: true` bloquea los agentes de sesión de los roles de `.agents\`, salvo `orquestador`, y remite a la guía de Herdr; también los bloquea si `settings.json` no permite saberlo.
- En `arquitecto` o `desarrollador-angular` exige que el encargo indique la carpeta del requerimiento y que cumpla los [marcadores](../.agents/skills/documentacion-especificaciones/references/artefactos-evidencias.md): spec sin preguntas abiertas o evidencia de pruebas unitarias. Con `pruebas-unitarias` desactivado no exige nada a `desarrollador-angular`. Excepción: a `desarrollador-angular` se le permite el andamiaje (el encargo dice «andamiaje», la spec no tiene preguntas abiertas y su proyecto, registrado en `projects.json`, aún no tiene `angular.json`), porque precede a las pruebas.
- Cubre los agentes de la sesión y `hc send` por nombre de rol, salvo el mensaje de espera al abrir el equipo.
- No intercepta envíos por dirección (`t7`) o con el destino en una variable, tareas pasadas a `hc run` ni `SendMessage`. Un mensaje en una variable se bloquea.
- Por eso, con `herdr.enabled: false`, reanudar un agente de sesión con `SendMessage` no pasa ninguna compuerta, mientras que con Herdr cada `hc send` sí. La [delegación](../guides/delegacion.md#elección-del-canal) pide una delegación nueva para cada fase o requerimiento.
- No cubre el [trabajo directo](../AGENTS.md#trabajo-directo): ahí las pruebas primero solo se exigen por instrucción.

### `proteger_adaptadores.py`

Revisa también las rutas de `apply_patch`; no intercepta escrituras por shell.

