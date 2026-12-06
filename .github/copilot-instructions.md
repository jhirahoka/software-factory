# Instrucciones del repositorio

- Escribe las instrucciones del repositorio en español.
- Delega commits, push, PR y despliegues en `devops`. Sigue las reglas de confirmación de la sección «Control de versiones» de `README.md`; no reescribas el historial.
- Usa Conventional Commits (`<tipo>(<ámbito opcional>): <descripción>`) con mensajes en inglés y Gitflow: `feature/*` desde y hacia `develop`, `release/*` desde `develop` hacia `main` y `develop`, y `hotfix/*` desde `main` hacia `main` y `develop`. Consulta `README.md` para los detalles.
- El flujo de trabajo sigue SDLC con TDD: escribe primero las pruebas unitarias, luego implementa hasta que pasen y después revisa el resultado. Consulta `README.md` para las fases y el flujo entre agentes.
- Los agentes están definidos en `.github\agents\`: `orquestador`, `analista-requisitos`, `arquitecto`, `pruebas-unitarias`, `desarrollador-angular`, `qa`, `revisor`, `devops` y `documentador`. El `orquestador` debe delegar cada fase al agente responsable; si no está disponible, informa el bloqueo en vez de asumir su rol.
- Mantén sincronizados `README.md`, `.github\agents\` y estas instrucciones cuando cambie el flujo o la lista de agentes.
