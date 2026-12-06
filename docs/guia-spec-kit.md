# Guía de Spec Kit (Windows, PowerShell y GitHub Copilot)

Spec Kit es el kit de [desarrollo basado en especificaciones (SDD)](https://github.com/github/spec-kit) de GitHub. Esta guía resume cómo instalarlo y usarlo en la fábrica. Las fuentes oficiales están al final.

> **Alcance de la verificación.** Esta guía se redactó leyendo la documentación oficial del proyecto el 2026-12-06 (versión más reciente vista: `v1.4.8`, en GitHub y PyPI). No se instaló, inicializó ni ejecutó ningún comando de Spec Kit en este repositorio. Los comandos `/speckit-*` no se han probado aquí.

## 1. CLI `specify` y comandos `/speckit-*`

Son dos cosas distintas:

| | CLI `specify` | Comandos de chat `/speckit-*` |
|---|---|---|
| Qué es | Programa de terminal: instala Spec Kit y prepara el proyecto (`specify init`). | Skills que el agente ejecuta dentro del chat. |
| Dónde se usan | PowerShell, en la raíz del proyecto. | El chat del agente (en Copilot, `/speckit-specify`, etc.). |
| Cuándo existen | Tras instalar `specify-cli`. | Tras `specify init --integration copilot`, y solo si el agente y la integración los cargan. |
| Qué hacen | Instalan el CLI, crean o actualizan archivos del proyecto. | Crean o editan artefactos (`spec.md`, `plan.md`, `tasks.md`…) paso a paso. |

Con la integración `copilot` en su modo por defecto, las skills se instalan en `.github/skills/speckit-<comando>/SKILL.md`. Según la documentación oficial, se invocan en el chat, **no** en la terminal.

**En este repositorio:** no hay skills `speckit-*` en `.github\skills\`. Antes de dar por disponibles los comandos de chat, comprueba la instalación (sección 5). Hay un ejecutable `specify` en el `PATH` de este equipo, pero no se ha comprobado su versión ni su origen.

## 2. Requisitos

- **Windows con PowerShell.** Los scripts de Spec Kit tienen variante PowerShell (`.ps1`), que es la predeterminada en Windows. Windows PowerShell 5.1 sigue soportado, pero la documentación indica que su soporte se retirará en un próximo *point release*. Se recomienda PowerShell 7 (`pwsh`); instálalo con `winget install --id Microsoft.PowerShell --source winget` y comprueba con `pwsh --version`.
- **Python 3.11 o superior** (requisito de `specify-cli` en PyPI).
- **uv** (recomendado) o **pipx**. En Windows: `winget install --id=astral-sh.uv -e`; después abre una terminal nueva y comprueba con `uv --version`.
- **Git**: opcional. Solo hace falta si activas la extensión `git`.
- **Agente de código:** la integración `copilot` cubre GitHub Copilot. Para los comandos de chat, usa VS Code o Copilot CLI con la integración instalada.

## 3. Instalación

> Ninguno de estos comandos se ha ejecutado para esta guía. Instalar requiere autorización explícita.

Ruta recomendada por la documentación oficial: instalar desde GitHub, fijada a una *release*. Sustituye `vX.Y.Z` por una etiqueta de la [página de releases](https://github.com/github/spec-kit/releases), con la `v` inicial (por ejemplo, `v1.4.8`):

```powershell
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git@vX.Y.Z
```

Alternativa desde PyPI, que instala la última versión publicada:

```powershell
uv tool install specify-cli
```

Efectos: instala el comando `specify` en un entorno aislado gestionado por uv; no modifica ningún proyecto. `uv tool install` no actualiza una instalación existente. Para reemplazarla, usa la misma herramienta con la que se instaló (`uv tool install --force specify-cli`, o `pipx install --force`). Una herramienta distinta puede dejar dos copias en el `PATH`.

### Verificación

```powershell
specify version
specify check
specify self check
```

- `specify version`: confirma que `specify` existe y muestra su versión. No indica si procede de PyPI o de GitHub.
- `specify check`: revisa el entorno local sin modificar nada.
- `specify self check`: consulta si hay una versión más reciente, sin cambiar la instalación.

Para actualizar, usa `specify self upgrade` (con `--dry-run` para ver el plan). Por defecto se ejecuta de inmediato. En Windows, uv no puede reemplazar el ejecutable en uso: en ese caso el comando imprime el comando de reinstalación que debes lanzar al salir. Requiere autorización.

## 4. Inicialización

> Inicializar crea o modifica archivos del proyecto. Pide autorización antes de ejecutarlo y revisa el diff después.

Efectos documentados de `specify init`: añade `.specify/` (plantillas, scripts y constitución) y los archivos de comandos o skills de la integración elegida. No reescribe la aplicación ni infiere especificaciones del comportamiento existente.

### 4.1 Proyecto nuevo

```powershell
specify init <nombre-del-proyecto> --integration copilot
```

Crea la carpeta `<nombre-del-proyecto>` y la inicializa. En una terminal interactiva, `init` puede preguntar por el agente y el tipo de script. En CI o agentes sin teclado, usa `--non-interactive`.

### 4.2 Proyecto existente

La documentación oficial recomienda este orden:

1. Confirma o guarda el trabajo local (commit o *stash*) y crea una rama para la adopción. Así cada archivo generado se revisa como un cambio normal.
2. Desde la raíz del repositorio:

   ```powershell
   specify init --here --integration copilot
   ```

3. Revisa el diff antes de continuar.

**Sobre `--force`:** `specify init --here --force` acepta la advertencia de fusión en un directorio no vacío y **puede reemplazar archivos en las rutas gestionadas que entren en conflicto**. No borra el resto de la aplicación, pero sí puede sobrescribir contenido. Úsalo solo después de un commit o copia de seguridad y con autorización explícita. Sin `--force`, `init --here` pide confirmación en un directorio no vacío.

Si Spec Kit ya está instalado en el proyecto, no uses `init --force` como actualización rutinaria. Usa `specify integration install copilot` (si falta la integración) o `specify integration upgrade copilot`, que bloquea los archivos modificados localmente salvo que se use `--force`.

Tras adoptarlo, la documentación recomienda elegir un primer cambio acotado (una funcionalidad o un arreglo), no «documentar todo el sistema existente».

## 5. Comprobar la integración

Desde la raíz del proyecto (comandos de solo lectura):

```powershell
specify integration status
Test-Path .\.specify
Test-Path .\.github\skills\speckit-specify\SKILL.md
```

`specify integration status` informa de la integración predeterminada, de las instaladas y de los archivos gestionados que faltan o han cambiado. Sale con código 0 si el estado es `ok` o `warning`, y con 1 si es `error`.

Si `SKILL.md` no existe, la integración no está instalada y los comandos `/speckit-*` no estarán disponibles en el chat. No los des por disponibles hasta que estas comprobaciones pasen y el agente los muestre.

## 6. Flujo recomendado

Spec Kit ofrece dos recorridos. Para funcionalidades de producción, sigue el completo. Para cambios pequeños, el corto (`specify`, `plan`, `tasks`, `implement`, `converge`).

Ejecuta cada comando en el chat del agente, **uno por uno**, y revisa el resultado antes del siguiente:

| Paso | Comando de chat | Para qué | Fase de la fábrica (orientativa) |
|---|---|---|---|
| 0 | `/speckit-constitution <principios>` | Principios del proyecto. Una vez por proyecto. | Principios de desarrollo del README |
| 1 | `/speckit-specify <descripción>` | Qué y por qué; sin stack técnico. | 2. Especificación |
| 2 | `/speckit-clarify [foco]` | Resuelve ambigüedades. | 3. Aclaración |
| 3 | `/speckit-plan <stack y arquitectura>` | Diseño técnico. | 4. Plan y diseño |
| 4 | `/speckit-checklist` | Lista de calidad de los requisitos (opcional). | 3 o 6 (control de calidad) |
| 5 | `/speckit-tasks` | Tareas ordenadas por dependencias. | 5. Tareas |
| 6 | `/speckit-analyze` | Revisa consistencia entre spec, plan y tareas. Solo lectura. | 6. Coherencia |
| 7 | `/speckit-implement` | Ejecuta las tareas. | 8. Implementación (después de la fase 7) |
| 8 | `/speckit-converge` | Compara código y artefactos; añade tareas si faltan. | 9. Revisión (apoyo, no sustituye a QA ni al revisor) |

Notas del flujo:

- `/speckit-implement` puede pedir confirmación si hay elementos sin marcar en la lista de calidad. Detente en ese punto y resuélvelo antes de continuar.
- `/speckit-converge` repite el ciclo: si añade tareas, ejecuta `/speckit-implement` y vuelve a converger hasta obtener **Converged**.
- La fábrica exige pruebas unitarias antes de implementar (fase 7). La documentación de Spec Kit no define esa fase; decide cuándo la ejecuta `pruebas-unitarias` antes de `/speckit-implement` (ver sección 8).
- **Directorio raíz y ubicación de las especificaciones:** `<factory-root>` es la carpeta de este repositorio (donde están `projects.json` y `.github\`). Los artefactos de especificación quedan siempre en `<factory-root>\.specs\NNN-nombre\`; esa ubicación es obligatoria, no opcional. El código y los demás cambios van en el proyecto activo. Antes de ejecutar un comando `/speckit-*` desde el proyecto, comunica al agente la ruta absoluta de destino, `<factory-root>\.specs\NNN-nombre\`. La documentación consultada usa `specs/<NNN-funcionalidad>/` como ejemplo; esta guía no ha verificado el directorio de salida de cada comando ni hay una opción documentada aquí para cambiarlo, así que no se usa ningún flag inventado. Tras cada comando, comprueba dónde quedaron los artefactos. Si aparecen en `specs/` o en cualquier carpeta de especificación dentro del proyecto activo, muévelos a `<factory-root>\.specs\NNN-nombre\` (movimiento obligatorio). Después revisa `git status` en el proyecto para confirmar que no quedan restos y no los incluyas en ningún commit del proyecto.

## 7. Límites y riesgos

- **`--force`** (en `init` y en `upgrade`): sobrescribe archivos gestionados o locales. Haz commit antes y revisa el diff después.
- **`specify self upgrade`** se ejecuta sin confirmación. Usa `--dry-run` primero.
- **Versiones antiguas:** un CLI anterior falla con las opciones actuales (por ejemplo, `specify init --integration` no existe en 0.1.6). Comprueba la versión con `specify version`.
- **Integración de Copilot:** `--integration-options="--no-model-invocation"` hace que las skills de Spec Kit se invoquen solo con `/` y no automáticamente por el modelo. Es opcional y la documentación indica que no es un bloqueo duro.
- **Despacho de flujos sin interacción:** por defecto Spec Kit añade `--yolo` a Copilot CLI (permite herramientas, rutas y URLs sin aprobación). Para desactivarlo, define `SPECKIT_COPILOT_ALLOW_ALL_TOOLS=0`. Esto solo aplica al despacho de flujos, no al uso en el chat.
- **Extensiones y presets:** solo se registran para la integración predeterminada; cambiar de integración requiere `specify integration use <clave>`.
- **Git:** Spec Kit no requiere Git. La extensión `git` añade ramas de funcionalidad, que no son necesarias para usar el flujo.

## 8. Decisiones abiertas

Las fuentes no resuelven estos puntos. Hasta que el responsable decida, no se aplican en el repositorio:

1. **Ubicación de las especificaciones (resuelta).** Decisión del usuario: `<factory-root>\.specs\NNN-nombre\` (raíz de la fábrica, no `specs/`), nunca dentro del proyecto activo. El manejo de la salida de Spec Kit está en la sección 6. Sigue pendiente verificar el directorio real de salida de cada comando.
2. **Agente que ejecuta cada comando `/speckit-*`.** No está definido si lo hace el `analista-requisitos`, el `arquitecto` u otro agente de la fábrica.
3. **Pruebas unitarias antes de implementar.** Hay que definir cómo encaja la fase 7 (pruebas primero) con `/speckit-implement`.
4. **Versión fijada.** Elegir la *release* que se estandariza. El ejemplo de la documentación oficial (`v0.12.11`) es anterior a la última versión (`v1.4.8`).
5. **Layout de Copilot.** Elegir entre skills (por defecto) y el layout `commands` (`--integration-options="--commands"`).

## Fuentes

Documentación oficial de [github/spec-kit](https://github.com/github/spec-kit), consultada el 2026-12-06:

- [README del proyecto](https://github.com/github/spec-kit/blob/main/README.md): comandos de instalación e inicialización.
- [Guía de instalación](https://github.com/github/spec-kit/blob/main/docs/installation.md): requisitos, rutas de instalación (fuente y PyPI), `specify version`, script PowerShell, `--non-interactive`, `--force`.
- [Quickstart SDD](https://github.com/github/spec-kit/blob/main/docs/quickstart.md): lista de comandos `/speckit-*` y orden del flujo.
- [Adoptar Spec Kit en un proyecto existente](https://github.com/github/spec-kit/blob/main/docs/how-to/existing-projects.md): `init --here`, riesgos de `--force`, primer cambio acotado.
- [Integración GitHub Copilot](https://github.com/github/spec-kit/blob/main/docs/integrations/copilot.md): rutas de skills, `--no-model-invocation`, `--commands`, `--yolo`.
- [Referencia del CLI de integraciones](https://github.com/github/spec-kit/blob/main/docs/integrations/cli.md): invocación de comandos, `integration install/use/upgrade/status`.
- [Actualización](https://github.com/github/spec-kit/blob/main/docs/upgrade.md): `specify self check/upgrade`, `integration upgrade`, confirmación de `init --here`.
- [Instalar uv](https://github.com/github/spec-kit/blob/main/docs/install/uv.md): comando de winget.
- [Paquete `specify-cli` en PyPI](https://pypi.org/project/specify-cli/): versión 1.4.8, Python `>=3.11`.
- [Releases de spec-kit](https://github.com/github/spec-kit/releases): última release `v1.4.8`.

Contexto de la fábrica: [README](../README.md#requisitos-y-herramientas), [guía de graphify](guia-graphify.md) y [guía de agenttrail](guia-agenttrail.md).
