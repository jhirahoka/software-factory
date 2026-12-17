# Despertar el equipo de un proyecto en Herdr

Procedimiento propio de Herdr (`herdr.enabled: true`) para preparar, usar, verificar y cerrar el equipo. Antes, aplica [Delegación](delegacion.md): elección del canal, requisitos previos e instrucciones iniciales, comunes a ambos modos.

Los marcadores `<...>` se sustituyen por valores de la sesión actual.

## 1. Inspección antes de delegar

```powershell
herdr-app status     # disponibilidad real y errores
hc ls --table        # agentes vivos, ubicación y estado
```

Decide la disponibilidad por `herdr-app status`, no por tener los comandos instalados. Que falte la terminal de un rol no es un bloqueo: prepárala. Dirígete a cada agente por el nombre de su rol. Los IDs de Herdr son **temporales**: obtén los actuales, no los inventes ni reutilices de otra sesión.

## 2. Apertura de las pestañas

Prepara solo a los responsables de la fase actual; avanza cuando la anterior produzca el resultado esperado. Abre las pestañas con [`despertar_equipo.py`](../scripts/despertar_equipo.py), indicando los roles (sin roles, todo el equipo):

```powershell
python "<factory-root>\scripts\despertar_equipo.py" analista-requisitos
```

El script crea en el espacio activo una pestaña por rol con una terminal de ese nombre, arranca la CLI configurada ([`herdr.defaults` y `herdr.roles`](../README.md#configuración-de-la-fábrica)), con el modelo de su adaptador, en `<factory-root>` (no en `path` del proyecto) y reutiliza las terminales vivas. No envía tareas ni inicia fases. Si informa un error, comunícalo al orquestador; no crees la pestaña a mano ni uses `pane.split` para iniciar agentes.

- Copilot no comunica a los hooks el rol de `--agent`; el script pasa `FACTORY_ROL` para aplicar el límite por rol. Un Copilot abierto a mano no lo tiene.
- Claude Code arranca con `--permission-mode auto` y puede pedir confirmación en su pestaña. Ningún modo sustituye las confirmaciones explícitas del usuario para commits, push y PR de [Flujos Git](../.agents/skills/flujos-git/references/confirmaciones.md).
- Una terminal reutilizada conserva la CLI y el modelo con que arrancó.

### Preparar todo el equipo y dejarlo en espera

Si el usuario pide «Despierta al equipo» antes de asignar o aclarar una especificación, prepara cada agente activo de la tabla del README por el canal configurado. Se aplica la [espera](delegacion.md#espera-y-cierre-del-equipo). Envía a cada agente que admita mensajes:

```text
El equipo está preparado en espera. No inicies tu fase, no redactes ni supongas una especificación, y no crees planes, tareas, pruebas ni cambios. Espera a que el usuario asigne y aclare la especificación y a que el orquestador te indique explícitamente tu fase. Se mantienen todas las compuertas SDLC/TDD y aprobaciones.
```

## 3. Enviar y esperar

```powershell
hc wait <rol>                                    # recién abierto: espera a que esté listo
hc send --wait <rol> "<INSTRUCCIONES_INICIALES>" # envía y espera el fin del turno
```

- Todo `hc send` a `arquitecto` o `desarrollador-angular`, incluidos los de seguimiento, lleva en el propio mensaje (no en una variable) la carpeta `.specs/...`; si no, lo bloquea la [compuerta de delegación](../README.md#hooks). Envía el mensaje de espera tal cual, sin añadidos.
- El agente informa con `hc send` a quien le envió el encargo: la dirección del atributo `from` de la etiqueta `<hc from="…">`. No escribas otra dirección en el encargo. Excepción: `documentador-codigo` no ejecuta comandos; deja el informe en su pantalla.
- Un solo `wait` por llamada de herramienta, sin `sleep` ni bucles: los informes llegan al terminar la llamada. Que venza el plazo (180 s) no es un fallo; vuelve a esperar.
- No sondees con `hc read`. Úsalo (`hc read --lines 50 <rol>`) solo si el estado es `blocked`, `error` o terminado (Herdr avisa solo en tus agentes), si el envío falla o devuelve `not_started`, o para recoger el informe de `documentador-codigo`. No reenvíes sin leer: el texto pudo llegar.

### Trabajo en paralelo

Qué puede ir a la vez lo fija [Delegación](delegacion.md#trabajo-en-paralelo). Hay una terminal por rol. Envía a todos sin `--wait` y después usa `hc wait --children any` o `all`. Para agentes que no abriste tú, `hc wait <rol>`.

### Reutilizar un agente vivo

- Antes de enviarle un encargo, mira su estado en `hc ls --table`. Si está `working`, espera; si está `blocked` o `error`, léelo.
- Envíale el encargo directamente: conserva su contexto. Si es de otro requerimiento, indica en las [instrucciones iniciales](delegacion.md#instrucciones-iniciales) que sustituye al anterior.
- No limpies su contexto con `/clear` ni `/new`: en Copilot abren una sesión sin el rol. Si necesita empezar de cero, pide confirmación para cerrar su pestaña (como en la [sección 5](#5-cierre-del-equipo)) y reábrela con el script.

## 4. Verificación final

Con Herdr, `herdr-app status` debe tener `errors` vacío y `hc ls --table`, cada agente vivo, sin errores, sin duplicados y en la pestaña con su nombre exacto. Si un nombre no coincide, informa al orquestador; no lo renombres ni cierres terminales (`hc kill`, `tab.close`) para reiniciar agentes sin confirmación del usuario.

## 5. Cierre del equipo

Cuándo cerrar lo fija [Delegación](delegacion.md#espera-y-cierre-del-equipo).

1. Identifica en vivo las pestañas del equipo del proyecto con `herdr-app ls` y `hc ls --table`, según la tabla de agentes.
2. Si hay agentes trabajando, trabajo pendiente u origen dudoso de pestañas o terminales, **no interrumpas ni cierres**. Resuelve el alcance con el usuario o comunica el bloqueo al llamador.
3. Cierra las pestañas seleccionadas una a una; finaliza todas las terminales de cada una:

   ```powershell
   herdr-app do tab.close --id "<ID_PESTAÑA>" --confirmed true
   ```

4. Verifica con `herdr-app ls` y `hc ls --table` que el equipo ya no aparece y el resto sigue intacto.

No cierres la sesión principal del orquestador, pestañas o procesos ajenos, Herdr ni el espacio completo.
