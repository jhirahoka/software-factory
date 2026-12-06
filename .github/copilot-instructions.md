# Instrucciones del repositorio

- Escribe las instrucciones del repositorio en español.
- Crea commits solo si el usuario los solicita y confirma los archivos exactos y el mensaje Conventional Commit. Infiere el título y el ámbito, si corresponde, de los diffs de los archivos que se incluirán. No hagas push ni reescribas el historial.
- Usa Conventional Commits (`<tipo>(<ámbito opcional>): <descripción>`) con mensajes en inglés y Gitflow: `feature/*` desde y hacia `develop`, `release/*` desde `develop` hacia `main` y `develop`, y `hotfix/*` desde `main` hacia `main` y `develop`. Consulta `README.md` para los detalles.
- El flujo de trabajo sigue SDLC con TDD: escribe primero las pruebas unitarias, luego implementa hasta que pasen y después revisa el resultado. Consulta `README.md` para las fases y el flujo entre agentes.
- Los agentes están definidos en `.github\agents\`: `orquestador`, `analista-requisitos`, `arquitecto`, `pruebas-unitarias`, `desarrollador-angular`, `qa`, `revisor`, `devops` y `documentador`. El `orquestador` coordina el flujo y delega cada fase.
- Mantén sincronizados `README.md`, `.github\agents\` y estas instrucciones cuando cambie el flujo o la lista de agentes.
