# Software Factory

La fábrica contiene definiciones de agentes, reglas, habilidades y guías; no contiene una aplicación propia.

## Coordinar el trabajo de los agentes {#orchestrate}
tech: Orquestador, instrucciones compartidas y seguimiento con agenttrail y graphify.
links: [herdr, specify, ship]
files: [.github/agents/orquestador.agent.md, .github/copilot-instructions.md, AGENTS.md, CLAUDE.md, PLAN.md, .gitignore, artefactos/agenttrail.md, artefactos/graphify.md]
- [x] Delegar las fases y respetar las compuertas {#orchestrate-flow}
  tech: .github/agents/orquestador.agent.md
- [x] Compartir las reglas de la fábrica con los agentes {#orchestrate-instructions}
  tech: .github/copilot-instructions.md
- [x] Definir cómo regenerar y consultar el mapa {#orchestrate-regenerate}
  by: copilot
  tech: PLAN.md, artefactos/agenttrail.md, AGENTS.md
- [x] Conservar las guías de agenttrail y graphify {#orchestrate-guides}
  tech: artefactos/agenttrail.md, artefactos/graphify.md
- [ ] Completar un recorrido de proyecto por el flujo entero {#orchestrate-first-run}
  tech: projects.json está vacío y no hay evidencia de un recorrido completo.

## Preparar el equipo de un proyecto {#herdr}
tech: Registro de proyectos, plantilla y guía de Herdr.
needs: [orchestrate]
files: [projects.json, templates/project.json, artefactos/herdr-equipo.md]
- [x] Mantener una lista y una plantilla de proyectos {#herdr-project-template}
  tech: projects.json, templates/project.json
- [x] Describir cómo abrir y cerrar el equipo en Herdr {#herdr-guide}
  tech: artefactos/herdr-equipo.md
- [ ] Registrar el primer proyecto {#herdr-register-project}
  tech: projects.json contiene una lista vacía.

## Convertir requisitos en especificaciones y planes {#specify}
tech: Agentes de requisitos y arquitectura, especificaciones y guía de Spec Kit.
needs: [orchestrate]
links: [build]
files: [.github/agents/analista-requisitos.agent.md, .github/agents/arquitecto.agent.md, .specs/**, artefactos/spec-kit.md]
- [x] Definir quién aclara y escribe los requisitos {#specify-agent}
  tech: .github/agents/analista-requisitos.agent.md
- [x] Definir quién diseña el plan y comprueba su coherencia {#specify-design-agent}
  tech: .github/agents/arquitecto.agent.md
- [x] Conservar los comandos de Spec Kit {#specify-guide}
  tech: artefactos/spec-kit.md

## Escribir pruebas antes de implementar {#build}
tech: Agentes de pruebas y desarrollo Angular, con sus habilidades.
needs: [specify]
links: [document, verify]
files: [.github/agents/pruebas-unitarias.agent.md, .github/agents/desarrollador-angular.agent.md, .github/skills/**]
- [x] Definir la escritura de pruebas y sus reglas {#build-tests-agent}
  tech: .github/agents/pruebas-unitarias.agent.md, .github/skills/unit-testing/SKILL.md
- [x] Definir la implementación Angular y sus reglas {#build-dev-agent}
  tech: .github/agents/desarrollador-angular.agent.md, .github/skills/angular-development/SKILL.md

## Documentar el código y el proyecto {#document}
tech: Agentes de documentación de código y documentación general.
needs: [build]
files: [.github/agents/documentador-codigo.agent.md, .github/agents/documentador.agent.md, README.md]
- [x] Definir la documentación de código después de las pruebas {#document-code-agent}
  tech: .github/agents/documentador-codigo.agent.md
- [x] Definir la documentación general del proyecto {#document-general-agent}
  tech: .github/agents/documentador.agent.md

## Comprobar y revisar el resultado {#verify}
tech: Agentes de QA y revisión de código y seguridad.
needs: [document]
links: [build]
files: [.github/agents/qa.agent.md, .github/agents/revisor.agent.md]
- [x] Definir la validación frente a los criterios de aceptación {#verify-qa-agent}
  tech: .github/agents/qa.agent.md
- [x] Definir la revisión y aprobación del cambio {#verify-review-agent}
  tech: .github/agents/revisor.agent.md

## Preparar versiones y despliegues {#ship}
tech: Agente de operaciones, Git, despliegue y reversión.
needs: [verify]
links: [orchestrate]
files: [.github/agents/devops.agent.md]
- [x] Definir la gestión de versiones, despliegue y reversión {#ship-agent}
  tech: .github/agents/devops.agent.md

## decisions
- Regenerado desde los archivos existentes y el historial reciente. Se conservan los siete identificadores de componentes del PLAN.md histórico, eliminado en 0ac2749; los archivos de guías presentes están ahora en artefactos/.
- Las casillas completadas acreditan la presencia de definiciones o guías, no que sus procedimientos se hayan ejecutado ni que las herramientas estén funcionando. No se verificaron Herdr, Spec Kit ni el panel agenttrail.
- El recorrido completo y el primer registro se conservan sin marcar por falta de evidencia: projects.json está vacío y no hay especificaciones ni entregas de proyecto en el árbol. Su procedencia actual es incierta; no se atribuyen a un roadmap vigente.
- No se recuperan como tareas activas los trabajos cancelados o efímeros del plan histórico. No se encontró documentación de trabajo en curso; no se infiere que los cambios locales preexistentes sean un handoff.
- El grafo existente es una referencia auxiliar: el comando graphify no pudo arrancar y su contenido se consultó en lectura directa. El mapa se contrastó con los archivos del árbol actual.
