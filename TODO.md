# Tareas de la fábrica

## Pendientes: flujo

- [x] Añadir a `settings.json` modificadores del flujo por rol (como `ux-designer`): si un rol está en `false`, no participa.
  - [x] Decidir qué roles se pueden desactivar y qué pasa con su fase, compuerta o relevo: todos salvo `orquestador`, según [Roles desactivados](README.md#roles-desactivados).
  - [x] Definir el formato en `settings.json`, el valor por defecto de un rol omitido y la migración de `ux-designer`.
  - [x] Cargar los roles activos al iniciar sesión (`cargar_contexto.py`), con sus pruebas.
  - [x] No abrir pestañas de roles desactivados (`despertar_equipo.py`), con sus pruebas.
  - [x] Bloquear en la compuerta de delegación los encargos a roles desactivados, con agentes de sesión y con `hc send`, con sus pruebas.
  - [x] Actualizar `README.md`, `AGENTS.md`, agentes y skills que describen el flujo, y regenerar los adaptadores.
  - [x] Probar en Claude Code y en Copilot que un rol desactivado no participa y que el flujo continúa: con `revisor` desactivado, ambos lo listan al iniciar y continúan sin él; el bloqueo de la delegación se probó en Claude Code, pero en Copilot solo con pruebas (no intentó delegar). Con Herdr y `disenador-ui-ux` desactivado, ambos omitieron su pestaña y encargaron la fase 4 a `arquitecto`; desde Claude Code también se bloqueó `hc send` al diseñador. No se probaron otros roles ni VS Code.

## Pendientes: investigación

- [ ] Investigar Claude Design para el proceso de diseño.
  - [ ] Evaluar el uso de canvas (paneles de edición conjunta) en la fase 4, para que `disenador-ui-ux` itere visualmente sobre pantallas o prototipos en vez de entregar solo texto al `arquitecto`.
    - [x] Revisión inicial (búsqueda web, sin pruebas): Claude Design funciona en Claude Code con `/design` y `/design-sync` (beta, comparte el límite de uso); los canvases de Copilot son de VS Code 1.142+ (preview, `chat.canvases.enabled`, sesiones locales con el arnés de Copilot, no en sesiones de Claude) y no se describen en Copilot CLI.
    - [ ] Probar `/design` y `/design-sync` con `design-systems\Nippi-design-system` en una sesión de Claude Code y decidir si `disenador-ui-ux` los usa y cómo entrega el bundle al `arquitecto`.
    - [ ] Confirmar si Copilot CLI ofrece alguna forma de canvas; si no, decidir si se omite en la fase 4 para los roles que usan Copilot.
