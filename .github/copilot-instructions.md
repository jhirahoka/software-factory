# Instrucciones del repositorio

Escribe estas instrucciones en español. Usa el [README](../README.md) como referencia para SDLC/TDD, principios de desarrollo, responsabilidades documentales y control de versiones; mantén sincronizados README, instrucciones y agentes cuando cambie el flujo o sus responsables.

## Uso eficiente del contexto y los tokens

Estas reglas se aplican a todos los agentes de la fábrica:

- Al asignar tareas, envía solo el objetivo, el alcance, las restricciones, los criterios de aceptación y el contexto necesarios.
- Reutiliza rutas y artefactos existentes; refiérelos en vez de copiar su contenido completo cuando baste una referencia.
- Acota búsquedas y lecturas; no repitas consultas si la información disponible sigue vigente.
- Agrupa lecturas y comprobaciones independientes cuando sea práctico.
- Divide o paraleliza tareas solo cuando aporte valor, sin duplicar agentes ni saltar dependencias.
- Solicita y entrega respuestas breves con resultados, pruebas, bloqueos y riesgos relevantes, respetando los informes exigidos por cada rol.
- Prefiere la solución mínima que cumpla el requisito, sin omitir validaciones ni aprobaciones obligatorias.

Estas reglas no alteran las responsabilidades, el orden SDLC/TDD, las compuertas ni la coordinación en Herdr.

## Flujo y agentes

- Sigue SDLC con TDD: pruebas unitarias antes de implementar, pruebas en verde antes de documentar y revisión aprobada antes del despliegue.
- Los agentes y sus responsabilidades están definidos en `.github\agents\`. El orquestador solo se invoca a petición explícita; cuando se invoque, delega cada fase al agente responsable, incluso si la tarea parece pequeña. En otro caso, encarga el trabajo directamente al rol apropiado.
- Cuando coordine el orquestador, aplica sus [reglas de delegación, estado, bloqueos y compuertas](agents/orquestador.agent.md); asigna tareas con criterios verificables y paraleliza solo trabajo independiente. El README resume estas reglas sin duplicar el procedimiento.
- Si un agente requerido no está disponible, informa el bloqueo en lugar de asumir su rol. No copies las definiciones de agentes a los proyectos registrados.
- Aplica Clean Architecture, SOLID, KISS y Clean Code. Corrige los incumplimientos antes de aprobar el cambio.
- En Herdr, sigue `.github\agents\orquestador.agent.md` y `artefactos\herdr-equipo.md`. Al pedir «Despierta al equipo», reutiliza el espacio activo y arranca las pestañas de agentes en el entorno de la fábrica (`<factory-root>`); no crees un espacio nuevo. No dupliques agentes ni pestañas. Delegar trabajo a un agente significa enviarle la tarea con `hc send` a su terminal/pestaña viva; no uses sesiones aisladas como sustituto de la pestaña. Si se prepara el equipo antes de aclarar una especificación, déjalo en espera: no inicia fases ni elimina aprobaciones.

## Git y proyectos

- Delega commits, push, PR y despliegues en `devops`. Usa Conventional Commits en inglés y Gitflow: `feature/*` desde y hacia `develop`, `release/*` desde `develop` hacia `main` y `develop`, y `hotfix/*` desde `main` hacia `main` y `develop`. Sigue las confirmaciones explícitas de `README.md`; no reescribas el historial.
- Al recibir `commit <nombre del proyecto>`, busca el proyecto por `name` en `projects.json`, resuelve su `path` desde la raíz de la fábrica y delega el commit al repositorio Git de esa ruta. No uses el repositorio de la fábrica. Si el proyecto no está registrado o su ruta no contiene un repositorio Git local, informa el bloqueo. Antes del commit, confirma los archivos exactos y el mensaje Conventional Commit en inglés.
- Al registrar un proyecto, exige `name` y `path`; si falta alguno, consúltalo con el usuario y no registres el proyecto hasta obtener ambos. No los inventes ni los dejes vacíos. Incluye siempre el campo `repository`, que puede quedar vacío si no existe un remoto.
- Para registrar un proyecto, verifica que tenga un repositorio Git local; el remoto es opcional. Si falta el local, pregunta si se debe crear y si será solo local o también en GitHub; si no se autoriza o falla la creación, no registres el proyecto. Distingue la ausencia de Git local de la ausencia de un remoto; no reinicialices ni modifiques repositorios existentes sin autorización. `devops` prepara `main` y `develop` locales y termina en `develop`.
- Una vez autorizada la creación de un repositorio nuevo, el commit inicial se crea sin aprobación adicional e incluye solo `README.md`: créalo predeterminado con el nombre del proyecto y su descripción cuando esté disponible, si no existe; usa el mensaje `docs: add initial README`. No sobrescribas un README existente ni incluyas otros archivos existentes. Para crear un remoto, confirma propietario, nombre y visibilidad; el push requiere una confirmación separada que identifique remoto, rama y commits. Si un paso se rechaza o falla, informa el estado real.

## Documentación y especificaciones

- Tras las pruebas en verde, `documentador-codigo` mantiene la documentación ligada al código y trabaja antes que `documentador`; ambos terminan antes de QA. El desarrollador no escribe documentación ligada al código. `documentador` mantiene README y guías generales solo en la fase 8; `devops`, la documentación operativa; `analista-requisitos`, las especificaciones.
- Trabaja desde la fábrica sobre la carpeta del proyecto activo: el código y los demás cambios pertenecen al proyecto; las especificaciones, a la fábrica. `<factory-root>` es la raíz de este repositorio; antes de ejecutar comandos desde el proyecto, el orquestador comunica al agente la ruta absoluta del requerimiento en la fábrica.
- Guarda cada requerimiento aprobado en `<factory-root>\.specs\NNN-nombre\`, con `spec.md`, `plan.md`, `tasks.md` y `evidencias\`. Usa siempre la ruta absoluta desde la raíz de la fábrica. `analista-requisitos` crea `spec.md`; `arquitecto`, `plan.md` y `tasks.md`.
- Añade solo evidencias nuevas en la carpeta del requerimiento; no modifiques evidencias existentes ni crees especificaciones o evidencias sin un requerimiento aprobado. El `revisor` es de solo lectura y comunica su decisión al llamador, quien encarga guardar su evidencia a un agente con permiso de escritura. No guardes especificaciones dentro del proyecto activo.
- Si la especificación contiene preguntas abiertas, consúltalas al usuario y espera respuesta antes de cerrar la aclaración o planificar.
