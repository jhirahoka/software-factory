# factory

A software factory: a set of Copilot agents that take a feature from idea to shipped code (SDLC with tests first). There is no application code in this repo yet — what exists is the agents, skills, rules and guides.

## Route each phase to the right agent under shared rules {#orchestrate}
tech: orquestador agent (model Auto, no tools restriction); rules in README.md and copilot-instructions.md
links: [herdr, specify, ship]
files: [.github/agents/orquestador.agent.md, README.md, .github/copilot-instructions.md, AGENTS.md, CLAUDE.md, PLAN.md, .gitignore, .claude/**]
- [x] Write the 11-phase workflow, Git rules and development principles {#orchestrate-rules}
  tech: README.md (Control de versiones, Principios de desarrollo, Flujo SDLC con TDD); commits 04ae66f, 6194d44
- [x] Give agents the repo instructions {#orchestrate-instructions}
  tech: .github/copilot-instructions.md
- [x] Keep factory agent definitions out of registered projects {#orchestrate-no-agent-copy}
  by: copilot
  tech: README.md, .github/copilot-instructions.md, docs/guia-herdr-equipo.md
  from: agent
- [x] Document who owns which documentation and which model/tools each agent gets {#orchestrate-ownership}
  tech: README.md (Reparto de la documentación, Modelos, Herramientas); matches frontmatter of all 10 *.agent.md
- [x] Commit the plan and agent-tracking files {#orchestrate-commit-tracking}
  tech: AGENTS.md, CLAUDE.md, PLAN.md, .gitignore are untracked in git status
  from: roadmap
- [x] Delegate each phase and stop at approval gates {#orchestrate-flow}
  tech: orquestador.agent.md (## Flujo, ## Compuertas, ## Reglas)
- [x] Define which Herdr tab runs which phase {#orchestrate-tabs}
  tech: orquestador.agent.md (## Ejecución en Herdr); mirrored in README.md
- [ ] Run one real project through all 11 phases {#orchestrate-first-run}
  tech: no project, spec or code exists in the repo to show a run happened

## Open the agent team in Herdr {#herdr}
tech: Herdr CLI (herdr-app, hc), projects.json
needs: [orchestrate]
files: [docs/guia-herdr-equipo.md, projects.json, README.md]
- [x] Open the requirements agent for the current session {#herdr-wake-session}
  by: copilot
  from: agent
- [x] Write the step-by-step guide to wake the team {#herdr-guide}
  tech: docs/guia-herdr-equipo.md (commit 7e14a31); steps are not executable here, so the procedure itself is unverified
- [x] Register the first project in the project list {#herdr-register-project}
  tech: projects.json is still `[]`; the guide expects a `path` entry per project
  from: roadmap
- [x] Document how to register projects from the template {#herdr-project-template}
  by: copilot
  tech: README.md, sección «Proyectos registrados»
  from: agent

## Turn ideas into clear specs and a design plan {#specify}
tech: analista-requisitos and arquitecto agents, .specs\ folders
needs: [orchestrate]
links: [build]
files: [.github/agents/analista-requisitos.agent.md, .github/agents/arquitecto.agent.md, .specs/**]
- [x] Define the requirements analyst and its clarification rule {#specify-agent}
  tech: analista-requisitos.agent.md
- [x] Write the first numbered spec in .specs {#specify-first-spec}
  tech: .specs/001-aplicacion-angular-base/especificacion.md
  from: roadmap
- [x] Plan the base Angular app for example10 and split it into checkable tasks {#specify-plan-001}
  by: arquitecto
  tech: .specs/001-aplicacion-angular-base/plan.md, tareas.md (T0-T10); spec 001 cancelled by the user, nothing was built
  from: agent
- [x] Get the user's choice of test tool for example10 (Vitest default vs required Jasmine/Karma) {#specify-001-test-runner}
  by: arquitecto
  tech: plan.md D1 resolved: Vitest (CLI default) after the unit-testing skill became framework-agnostic
  from: agent

- [x] Define the architect (plan, tasks, spec/plan/task consistency check) {#specify-design-agent}
  tech: arquitecto.agent.md

## Write tests first, then the code {#build}
tech: pruebas-unitarias and desarrollador-angular agents, Angular and framework-agnostic unit-testing skills
needs: [specify]
links: [document, verify]
files: [.github/agents/pruebas-unitarias.agent.md, .github/agents/desarrollador-angular.agent.md, .github/skills/**]
- [x] Define the test writer and the unit-testing style rules {#build-tests-agent}
  tech: pruebas-unitarias.agent.md, skills/unit-testing/SKILL.md
- [x] Define the Angular developer and the Angular coding rules {#build-dev-agent}
  tech: desarrollador-angular.agent.md, skills/angular-development/SKILL.md

## Document the code and the project {#document}
tech: documentador-codigo (TSDoc, comments only) and documentador (README, guides) agents
needs: [build]
files: [.github/agents/documentador-codigo.agent.md, .github/agents/documentador.agent.md]
- [x] Define the code documenter with no shell and comment-only edits {#document-code-agent}
  tech: documentador-codigo.agent.md (commit b6e4232)
- [x] Define the general documenter {#document-general-agent}
  tech: documentador.agent.md

## Check and approve the result {#verify}
tech: qa and revisor agents
needs: [document]
links: [build]
files: [.github/agents/qa.agent.md, .github/agents/revisor.agent.md]
- [x] Define QA against acceptance criteria {#verify-qa-agent}
  tech: qa.agent.md
- [x] Define the code and security reviewer who approves or rejects {#verify-review-agent}
  tech: revisor.agent.md

## Commit, release and track versions {#ship}
tech: devops agent, Conventional Commits, Gitflow
needs: [verify]
links: [orchestrate]
files: [.github/agents/devops.agent.md, docs/guia-agenttrail.md]
- [x] Start the live Agenttrail dashboard for this session {#ship-agenttrail-session}
  by: copilot
  from: agent
- [x] Define the Git, deploy and rollback agent with explicit-confirmation rules {#ship-agent}
  tech: devops.agent.md
- [ ] Write the first operational guide (deploy and rollback) {#ship-ops-guide}
  tech: no operational docs exist; README assigns them to devops
- [x] Start Agenttrail on Windows {#ship-agenttrail-startup}
  by: copilot
  tech: document the tested `npx --yes agenttrail . --no-open` command and open the local dashboard

## decisions
- Spec 001 (example10): generate with Angular CLI 22.3.0 using `--style=scss --routing --ssr=false --skip-git --interactive=false`. example10 gets no Git repo because the orchestrator said so. The tasks stay under `specify` and `build`; no new component is added because example10 lives outside this repo.
- Spec 001 uses Vitest, the CLI default, now that the `unit-testing` skill works with any test framework (QA and reviewer confirmed). Spec 001 is still blocked by the tests-first rule. The app has no code of its own, so no new unit test can run and fail before `ng new` without extra tooling or a spec change. A check that the folder is empty is not accepted as the failing step. The user must choose: an explicit TDD exception, or a spec change that adds behavior of our own (plan.md D4).
- 2026-12-06: the user cancelled spec 001 (base Angular app for example10) while the TDD decision (D4) was still open. The `specify-001-tdd-gate` blocker was removed from the plan. The example10 app was not generated. The spec, plan and task files stay in `.specs/001-aplicacion-angular-base/` as history and were not deleted. The `unit-testing` skill change, which made the rules work with any test framework, stays as it is.
- For this session, start Agenttrail and open only the requirements phase until a clarified specification exists; do not infer a feature or authorize version-control or deployment operations.
- Backfilled PLAN.md from the code and git log (6 commits, all 2026-12-06). The repo holds no application source, tests, or specs, so the 7 components map to the real parts that exist. Stable plumbing (README rules, repo instructions) is folded into `orchestrate`, and the single-agent `design` into `specify`; Herdr, build, document, verify and ship keep their own cards as separate agent-owned areas.
- [x] means the file named on the `tech:` line exists in the working tree; it does not mean the agent has ever run. No agent has been exercised on a project here, so `orchestrate-first-run` stays unchecked.
- Cross-checked README against the code: the model and tools tables match every `*.agent.md` frontmatter. The README mentions no roadmap, so open tasks come from gaps (empty `.specs\`, `projects.json` = `[]`, untracked files) and are tagged `from: roadmap` only where a doc implies them; `from:` omitted where unsure.
- No `by:` lines on backfilled [x] tasks: authorship is not recorded in the repo. No task is `[~]`; nothing is in flight and no handoff or build doc exists.
- Not verified: the Herdr guide's commands (`herdr-app`, `hc`) were not run, so `herdr-guide` is checked only for the guide existing.
