# Instrucciones del repositorio

- Escribe las instrucciones del repositorio en español.
- Delega commits, push, PR y despliegues en `devops`. Sigue las reglas de confirmación de la sección «Control de versiones» de `README.md`; no reescribas el historial.
- Usa Conventional Commits (`<tipo>(<ámbito opcional>): <descripción>`) con mensajes en inglés y Gitflow: `feature/*` desde y hacia `develop`, `release/*` desde `develop` hacia `main` y `develop`, y `hotfix/*` desde `main` hacia `main` y `develop`. Consulta `README.md` para los detalles.
- El flujo de trabajo sigue SDLC con TDD: escribe primero las pruebas unitarias, luego implementa hasta que pasen y después revisa el resultado. Consulta `README.md` para las fases y el flujo entre agentes.
- Los agentes están definidos en `.github\agents\`: `orquestador`, `analista-requisitos`, `arquitecto`, `pruebas-unitarias`, `desarrollador-angular`, `qa`, `revisor`, `devops` y `documentador`. El `orquestador` debe delegar cada fase al agente responsable; si no está disponible, informa el bloqueo en vez de asumir su rol.
- Siempre delega las tareas en un subagente con el rol apropiado, aunque parezcan pequeñas; no las ejecutes directamente.
- En Herdr, el orquestador gestiona pestañas y paneles según `.github\agents\orquestador.agent.md`, y todo agente remite bloqueos y solicitudes de permiso al orquestador con `hc send`, sin eludir aprobaciones.
- Almacena las especificaciones en `.specs\`, cada requerimiento en su propia carpeta con número de orden (p. ej. `.specs\001-nombre\`).
- Si una especificación en `.specs\` contiene preguntas abiertas o requisitos por aclarar, no asumas una respuesta: consulta al usuario y espera su respuesta antes de cerrar la aclaración o avanzar a planificación.
- Mantén sincronizados `README.md`, `.github\agents\` y estas instrucciones cuando cambie el flujo o la lista de agentes.
