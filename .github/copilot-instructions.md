# Instrucciones del repositorio

- Escribe las instrucciones del repositorio en español.
- Delega commits, push, PR y despliegues en `devops`. Sigue las reglas de confirmación de la sección «Control de versiones» de `README.md`; no reescribas el historial.
- Usa Conventional Commits (`<tipo>(<ámbito opcional>): <descripción>`) con mensajes en inglés y Gitflow: `feature/*` desde y hacia `develop`, `release/*` desde `develop` hacia `main` y `develop`, y `hotfix/*` desde `main` hacia `main` y `develop`. Consulta `README.md` para los detalles.
- El flujo de trabajo sigue SDLC con TDD: escribe primero las pruebas unitarias, luego implementa hasta que pasen y después revisa el resultado. Consulta `README.md` para las fases y el flujo entre agentes.
- Todo el código sigue Clean Architecture, SOLID, KISS y Clean Code. Las reglas detalladas están en la sección «Principios de desarrollo» de `README.md`; el código que no las cumpla se corrige antes de aprobarlo.
- Los agentes están definidos en `.github\agents\`: `orquestador`, `analista-requisitos`, `arquitecto`, `pruebas-unitarias`, `desarrollador-angular`, `documentador-codigo`, `qa`, `revisor`, `devops` y `documentador`. El `orquestador` debe delegar cada fase al agente responsable; si no está disponible, informa el bloqueo en vez de asumir su rol.
- Los proyectos registrados no necesitan contener agentes. No copies las definiciones de agentes de la fábrica a los proyectos.
- La documentación ligada al código (JSDoc/TSDoc, comentarios de lógica no obvia, arquitectura de módulos y ejemplos de API) la mantiene `documentador-codigo` tras las pruebas en verde; el `desarrollador-angular` no la escribe. La documentación general del proyecto y las guías de uso las mantiene `documentador`; las guías operativas, `devops`; y las especificaciones, `analista-requisitos`. El reparto completo está en `README.md`, sección «Reparto de la documentación».
- Siempre delega las tareas en un subagente con el rol apropiado, aunque parezcan pequeñas; no las ejecutes directamente.
- En Herdr, el orquestador gestiona pestañas y paneles según `.github\agents\orquestador.agent.md`, y todo agente remite bloqueos y solicitudes de permiso al orquestador con `hc send`, sin eludir aprobaciones. Excepción: `documentador-codigo` no tiene shell; reporta sus pendientes, bloqueos y preguntas al agente llamador en su informe final, y no invoca al orquestador ni usa shell.
- Trabaja bajo el contexto de la fábrica, sobre la carpeta del proyecto activo: el código y los demás cambios pertenecen a ese proyecto.
- Almacena las especificaciones en `<factory-root>\.specs\NNN-nombre\` (ruta absoluta desde la raíz de la fábrica, la carpeta de este repositorio), cada requerimiento en su propia carpeta con número de orden (p. ej. `.specs\001-nombre\`). Nunca las crees con ruta relativa ni dentro del proyecto activo.
- Si una especificación en `.specs\` contiene preguntas abiertas o requisitos por aclarar, no asumas una respuesta: consulta al usuario y espera su respuesta antes de cerrar la aclaración o avanzar a planificación.
- Mantén sincronizados `README.md`, `.github\agents\` y estas instrucciones cuando cambie el flujo o la lista de agentes.
