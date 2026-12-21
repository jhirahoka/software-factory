"""Pruebas de la compuerta de delegación, sobre una copia temporal de la fábrica."""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1]
REQUERIMIENTO = ".specs/mi.proyecto/001-requerimiento"
SPEC = "# Spec\n\n## Preguntas abiertas\n\nNinguna.\n"
AJUSTES_INVALIDOS = ({"ux-designer": True}, {"roles": []}, {"roles": {"orquestador": False}},
                     {"roles": {"inventado": False}}, {"roles": {"qa": 0}})
ESTADOS_ILEGIBLES = (None, "no es json", "[]", "{}", '{"herdr": {}}', '{"herdr": {"enabled": "false"}}')


class CompuertaDelegacionTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        (self.raiz / ".hooks").mkdir()
        for script in HOOKS.glob("*.py"):
            shutil.copy(script, self.raiz / ".hooks")
        self.carpeta = self.raiz / REQUERIMIENTO
        (self.carpeta / "evidencias").mkdir(parents=True)
        self.spec(SPEC)
        (self.raiz / ".agents").mkdir()
        for rol in ("arquitecto", "desarrollador-angular", "pruebas-unitarias", "revisor", "orquestador", "qa"):
            (self.raiz / ".agents" / f"{rol}.agent.md").write_text("x", encoding="utf-8")
        shutil.copy(HOOKS.parent / "roles.json", self.raiz / "roles.json")
        self.herdr(False)

    def herdr(self, activado: bool, **otros) -> None:
        ajustes = json.dumps({"herdr": {"enabled": activado}, **otros})
        (self.raiz / "settings.json").write_text(ajustes, encoding="utf-8")

    def spec(self, texto: str) -> None:
        (self.carpeta / "spec.md").write_bytes(texto.encode("utf-8"))

    def evidencia(self, nombre: str) -> None:
        (self.carpeta / "evidencias" / nombre).write_text("x", encoding="utf-8")

    def ejecutar(self, entrada) -> subprocess.CompletedProcess:
        texto = entrada if isinstance(entrada, str) else json.dumps(entrada)
        return subprocess.run(
            [sys.executable, str(self.raiz / ".hooks" / "compuerta_delegacion.py")],
            input=texto.encode("utf-8"), capture_output=True, cwd=tempfile.gettempdir(),
        )

    def delegar(self, rol: str, prompt: str) -> int:
        entrada = {"tool_name": "Agent", "tool_input": {"subagent_type": rol, "prompt": prompt}}
        return self.ejecutar(entrada).returncode

    def planificar(self) -> int:
        return self.delegar("arquitecto", f"Planifica {REQUERIMIENTO}")

    def enviar(self, comando: str, herramienta: str = "Bash") -> int:
        return self.ejecutar({"tool_name": herramienta, "tool_input": {"command": comando}}).returncode

    def mensaje_de_espera(self) -> str:
        guia = (HOOKS.parent / "guides" / "herdr-equipo.md").read_text(encoding="utf-8")
        return re.search(r"```text\n(El equipo está preparado en espera\..*?)\n```", guia, re.DOTALL)[1]

    def delegaciones(self, rol: str) -> dict:
        """El mismo encargo por cada canal y plataforma."""
        comando = f'hc send {rol} "Trabaja en {REQUERIMIENTO}"'
        encargo = f"Trabaja en {REQUERIMIENTO}"
        return {
            "agente en Claude Code": {"tool_name": "Agent", "tool_input": {"subagent_type": rol, "prompt": encargo}},
            "agente en Copilot": {"toolName": "task", "toolArgs": {"agent_type": rol, "prompt": encargo}},
            "hc send en Claude Code": {"tool_name": "Bash", "tool_input": {"command": comando}},
            "hc send en Copilot": {"toolName": "powershell", "toolArgs": {"command": comando}},
        }

    def test_should_allow_planning_when_there_are_no_open_questions(self):
        for texto in (SPEC, SPEC.replace("\n", "\r\n"), "\ufeff" + SPEC, SPEC + "\n## Notas\n\n¿algo?\n"):
            with self.subTest(texto=texto):
                self.spec(texto)
                self.assertEqual(self.planificar(), 0)

    def test_should_block_planning_when_there_are_open_questions_or_no_marker(self):
        for texto in (SPEC.replace("Ninguna.", "- ¿Quién aprueba?"), SPEC.replace("Ninguna.", "Ninguna.\n- ¿Y?"),
                      SPEC.replace("Ninguna.", ""), "# Spec\n\nNinguna.\n"):
            with self.subTest(texto=texto):
                self.spec(texto)
                self.assertEqual(self.planificar(), 2)

    def test_should_block_implementing_when_there_is_no_unit_test_evidence(self):
        self.evidencia("revision.md")
        entrada = {"tool_input": {"subagent_type": "desarrollador-angular", "prompt": f"Implementa {REQUERIMIENTO}"}}
        self.assertEqual(self.ejecutar(entrada).returncode, 2)

    def test_should_name_pruebas_unitarias_when_blocking_implementation_without_evidence(self):
        self.evidencia("revision.md")
        entrada = {"tool_input": {"subagent_type": "desarrollador-angular", "prompt": f"Implementa {REQUERIMIENTO}"}}
        self.assertIn("pruebas-unitarias", self.ejecutar(entrada).stderr.decode("utf-8"))

    def test_should_allow_implementing_when_unit_test_evidence_exists(self):
        self.evidencia("pruebas-unitarias-rojo.md")
        self.assertEqual(self.delegar("desarrollador-angular", f"Implementa {REQUERIMIENTO}"), 0)

    def con_plan_y_tareas(self, tareas: str = "T01 Andamiaje del servidor") -> None:
        (self.carpeta / "plan.md").write_text("x", encoding="utf-8")
        (self.carpeta / "tasks.md").write_text(tareas, encoding="utf-8")

    def andamiaje(self, encargo: str = "Andamiaje de {r}") -> int:
        return self.delegar("desarrollador-angular", encargo.format(r=REQUERIMIENTO))

    def test_should_allow_scaffolding_when_spec_has_no_open_questions_and_plan_and_tasks_exist(self):
        self.con_plan_y_tareas()
        self.assertEqual(self.andamiaje(), 0)

    def test_should_allow_scaffolding_when_the_same_folder_is_named_several_times(self):
        self.con_plan_y_tareas()
        self.assertEqual(self.andamiaje("Andamiaje de {r}. Lee {r}/tasks.md y {r}/plan.md"), 0)

    def test_should_block_scaffolding_when_plan_or_tasks_are_missing(self):
        for faltante in ("plan.md", "tasks.md"):
            with self.subTest(faltante):
                self.con_plan_y_tareas()
                (self.carpeta / faltante).unlink()
                self.assertEqual(self.andamiaje(), 2)

    def test_should_block_scaffolding_when_tasks_do_not_plan_it(self):
        self.con_plan_y_tareas("T01 Implementar el servidor")
        self.assertEqual(self.andamiaje(), 2)

    def test_should_block_scaffolding_when_several_folders_are_named(self):
        self.con_plan_y_tareas()
        otra = self.raiz / ".specs/mi.proyecto/002-otro"
        otra.mkdir(parents=True)
        (otra / "spec.md").write_text(SPEC, encoding="utf-8")
        self.assertEqual(self.andamiaje("Andamiaje de {r} y .specs/mi.proyecto/002-otro"), 2)

    def test_should_block_implementing_when_encargo_does_not_ask_for_scaffolding(self):
        self.con_plan_y_tareas()
        self.assertEqual(self.delegar("desarrollador-angular", f"Implementa {REQUERIMIENTO}"), 2)

    def test_should_block_scaffolding_when_spec_has_open_questions(self):
        self.con_plan_y_tareas()
        self.spec(SPEC.replace("Ninguna.", "¿Algo?"))
        self.assertEqual(self.andamiaje(), 2)

    def test_should_recognize_absolute_path_when_separator_or_punctuation_varies(self):
        absoluta = str(self.carpeta)
        for ruta in (absoluta, absoluta.replace("\\", "/"), f"`{REQUERIMIENTO}/spec.md`.",
                     REQUERIMIENTO.replace("/", "\\") + "\\", f"({REQUERIMIENTO})."):
            with self.subTest(ruta):
                self.assertEqual(self.delegar("arquitecto", f"Planifica {ruta}"), 0)

    def test_should_block_when_there_is_no_path_or_the_folder_does_not_exist(self):
        for prompt in ("Planifica el login", "Planifica .specs/", "Planifica .specs/mi.proyecto/002-otro",
                       f"Planifica {REQUERIMIENTO} y .specs/mi.proyecto/002-otro"):
            for rol in ("arquitecto", "desarrollador-angular"):
                with self.subTest(prompt, rol=rol):
                    self.assertEqual(self.delegar(rol, prompt), 2)

    def test_should_not_check_other_roles_when_delegating(self):
        for rol in ("pruebas-unitarias", "revisor", "general-purpose", None):
            with self.subTest(rol):
                self.assertEqual(self.delegar(rol, "sin ruta"), 0)

    def test_should_apply_the_gate_to_copilot_task_entries_when_prompt_varies(self):
        for prompt, esperado in (("sin ruta", 2), (f"Planifica {REQUERIMIENTO}", 0)):
            argumentos = {"agent_type": "arquitecto", "prompt": prompt}
            for valor in (argumentos, json.dumps(argumentos)):
                with self.subTest(prompt, tipo=type(valor).__name__):
                    self.assertEqual(self.ejecutar({"toolName": "task", "toolArgs": valor}).returncode, esperado)

    def test_should_apply_the_gate_to_hc_send_from_claude_code_when_command_is_sent(self):
        for rol in ("arquitecto", "desarrollador-angular"):
            for mensaje, esperado in (("Planifica el login", 2), (f"Trabaja en {REQUERIMIENTO}", 0)):
                self.evidencia("pruebas-unitarias.md")
                for herramienta in ("Bash", "PowerShell"):
                    with self.subTest(mensaje, rol=rol, herramienta=herramienta):
                        self.assertEqual(self.enviar(f'hc send {rol} "{mensaje}"', herramienta), esperado)

    def test_should_apply_the_gate_to_hc_send_from_copilot_when_command_is_sent(self):
        for mensaje, esperado in (("sin ruta", 2), (f"Planifica {REQUERIMIENTO}", 0)):
            argumentos = {"command": f"hc send arquitecto '{mensaje}'"}
            for valor in (argumentos, json.dumps(argumentos)):
                with self.subTest(mensaje, tipo=type(valor).__name__):
                    self.assertEqual(self.ejecutar({"toolName": "powershell", "toolArgs": valor}).returncode, esperado)

    def test_should_recognize_all_hc_send_forms_when_command_uses_a_known_form(self):
        for comando in (
            'hc send --wait arquitecto "x"',
            'hc send --wait --timeout 300 --if idle --force --json arquitecto "x"',
            'hc send --timeout=300 arquitecto "x"',
            "hc --json send arquitecto x",
            'hc send "arquitecto" "x"',
            "hc send equipo/arquitecto 'x'",
            'hc.exe send arquitecto "x"',
            '& "C:\\Program Files\\herdr\\hc.exe" send arquitecto "x"',
            '/c/herdr-core/hc send arquitecto "x"',
            'cd x && hc send arquitecto "x"',
            'hc send --wait \\\n  arquitecto "x"',
            'hc send arquitecto "Planifica\nel login"',
        ):
            with self.subTest(comando):
                self.assertEqual(self.enviar(comando), 2)

    def test_should_allow_multiline_briefing_when_it_includes_the_folder(self):
        self.assertEqual(self.enviar(f"hc send arquitecto @'\nPlanifica:\n{REQUERIMIENTO}\n'@", "PowerShell"), 0)

    def test_should_evaluate_each_hc_send_with_its_own_text_when_several_are_chained(self):
        con_carpeta = f'hc send arquitecto "Planifica {REQUERIMIENTO}"'
        for comando, esperado in (
            (f'{con_carpeta}; hc send desarrollador-angular "x"', 2),
            (f'hc send arquitecto "x"\n{con_carpeta}', 2),
            (f'{con_carpeta}\nhc send revisor "Revisa .specs/mi.proyecto/002-otro"', 0),
        ):
            with self.subTest(comando):
                self.assertEqual(self.enviar(comando), esperado)

    def test_should_allow_other_targets_and_mentions_when_no_factory_role_is_addressed(self):
        for comando in (
            'hc send revisor "sin ruta"',
            'hc send t7 "Informe para arquitecto"',
            "hc wait arquitecto",
            "hc read --lines 50 arquitecto",
            'git commit -m "docs: usa hc send arquitecto"',
            'echo "hc send arquitecto x"',
        ):
            with self.subTest(comando):
                self.assertEqual(self.enviar(comando), 0)

    def test_should_allow_only_the_full_wait_message_from_the_guide_when_message_matches(self):
        espera = self.mensaje_de_espera()
        for comando, esperado in (
            (f'hc send arquitecto "{espera}"', 0),
            (f'hc send desarrollador-angular "{espera}" --wait', 0),
            (f'hc send arquitecto "{espera}"\nhc send desarrollador-angular "{espera}"', 0),
            (f'hc send arquitecto "{espera} Planifica el login."', 2),
        ):
            with self.subTest(comando):
                self.assertEqual(self.enviar(comando), esperado)

    def test_should_return_code_2_when_herdr_is_enabled_and_a_session_agent_is_used(self):
        self.herdr(True)
        for entrada in (
            {"tool_name": "Agent", "tool_input": {"subagent_type": "revisor", "prompt": "x"}},
            {"toolName": "task", "toolArgs": {"agent_type": "arquitecto", "prompt": f"Planifica {REQUERIMIENTO}"}},
        ):
            with self.subTest(entrada=entrada):
                self.assertEqual(self.ejecutar(entrada).returncode, 2)

    def test_should_point_to_the_herdr_guide_when_herdr_is_enabled_and_a_session_agent_is_used(self):
        self.herdr(True)
        for entrada in (
            {"tool_name": "Agent", "tool_input": {"subagent_type": "revisor", "prompt": "x"}},
            {"toolName": "task", "toolArgs": {"agent_type": "arquitecto", "prompt": f"Planifica {REQUERIMIENTO}"}},
        ):
            with self.subTest(entrada=entrada):
                self.assertIn("guides/herdr-equipo.md", self.ejecutar(entrada).stderr.decode("utf-8"))

    def test_should_return_code_2_when_herdr_state_cannot_be_read(self):
        ajustes = self.raiz / "settings.json"
        for texto in ESTADOS_ILEGIBLES:
            with self.subTest(texto=texto):
                ajustes.unlink(missing_ok=True)
                if texto is not None:
                    ajustes.write_text(texto, encoding="utf-8")
                self.assertEqual(self.ejecutar({"tool_input": {"subagent_type": "revisor", "prompt": "x"}}).returncode, 2)

    def test_should_name_settings_json_when_herdr_state_cannot_be_read(self):
        ajustes = self.raiz / "settings.json"
        for texto in ESTADOS_ILEGIBLES:
            with self.subTest(texto=texto):
                ajustes.unlink(missing_ok=True)
                if texto is not None:
                    ajustes.write_text(texto, encoding="utf-8")
                motivo = self.ejecutar({"tool_input": {"subagent_type": "revisor", "prompt": "x"}}).stderr
                self.assertIn(b"settings.json", motivo)

    def test_should_allow_general_purpose_agent_when_herdr_state_cannot_be_read(self):
        ajustes = self.raiz / "settings.json"
        for texto in ESTADOS_ILEGIBLES:
            with self.subTest(texto=texto):
                ajustes.unlink(missing_ok=True)
                if texto is not None:
                    ajustes.write_text(texto, encoding="utf-8")
                self.assertEqual(self.delegar("general-purpose", "x"), 0)

    def test_should_return_deny_decision_to_copilot_when_blocking(self):
        self.herdr(True)
        resultado = self.ejecutar({"toolName": "task", "toolArgs": {"agent_type": "revisor", "prompt": "x"}})
        self.assertEqual(json.loads(resultado.stdout.decode("utf-8"))["permissionDecision"], "deny")

    def test_should_give_the_herdr_guide_as_reason_to_copilot_when_blocking(self):
        self.herdr(True)
        resultado = self.ejecutar({"toolName": "task", "toolArgs": {"agent_type": "revisor", "prompt": "x"}})
        self.assertIn("guides/herdr-equipo.md", json.loads(resultado.stdout.decode("utf-8"))["permissionDecisionReason"])

    def test_should_allow_orquestador_and_generic_agents_when_herdr_is_enabled(self):
        self.herdr(True)
        for rol in ("orquestador", "general-purpose", "Explore", None):
            with self.subTest(rol):
                self.assertEqual(self.delegar(rol, "x"), 0)

    def test_should_allow_hc_send_to_a_role_when_herdr_is_enabled(self):
        self.herdr(True)
        self.assertEqual(self.enviar('hc send revisor "Revisa el hook"'), 0)

    def test_should_allow_session_agents_when_herdr_is_disabled(self):
        self.herdr(False)
        self.assertEqual(self.delegar("revisor", "x"), 0)

    def test_should_block_delegation_to_a_disabled_role_on_every_channel_when_role_is_disabled(self):
        for herdr in (False, True):
            self.herdr(herdr, roles={"revisor": False})
            for canal, entrada in self.delegaciones("revisor").items():
                with self.subTest(canal, herdr=herdr):
                    self.assertEqual(self.ejecutar(entrada).returncode, 2)

    def test_should_say_the_role_is_disabled_when_blocking_a_disabled_role(self):
        for herdr in (False, True):
            self.herdr(herdr, roles={"revisor": False})
            for canal, entrada in self.delegaciones("revisor").items():
                with self.subTest(canal, herdr=herdr):
                    self.assertIn("revisor está desactivado", self.ejecutar(entrada).stderr.decode("utf-8"))

    def test_should_point_to_the_readme_when_blocking_a_disabled_role(self):
        for herdr in (False, True):
            self.herdr(herdr, roles={"revisor": False})
            for canal, entrada in self.delegaciones("revisor").items():
                with self.subTest(canal, herdr=herdr):
                    self.assertIn("README.md", self.ejecutar(entrada).stderr.decode("utf-8"))

    def test_should_return_deny_decision_to_copilot_when_blocking_a_disabled_role(self):
        for herdr in (False, True):
            self.herdr(herdr, roles={"revisor": False})
            for canal, entrada in self.delegaciones("revisor").items():
                if "toolArgs" in entrada:
                    with self.subTest(canal, herdr=herdr):
                        salida = json.loads(self.ejecutar(entrada).stdout.decode("utf-8"))
                        self.assertEqual(salida["permissionDecision"], "deny")

    def test_should_allow_the_wait_message_to_a_disabled_role_when_role_is_disabled(self):
        self.herdr(True, roles={"revisor": False})
        self.assertEqual(self.enviar(f'hc send revisor "{self.mensaje_de_espera()}"'), 0)

    def test_should_not_affect_active_roles_when_one_role_is_disabled(self):
        self.herdr(False, roles={"revisor": False, "arquitecto": True})
        for canal, entrada in self.delegaciones("arquitecto").items():
            with self.subTest(canal):
                self.assertEqual(self.ejecutar(entrada).returncode, 0)

    def test_should_allow_implementing_without_evidence_when_unit_tests_role_is_disabled(self):
        self.herdr(False, roles={"pruebas-unitarias": False})
        for canal, entrada in self.delegaciones("desarrollador-angular").items():
            with self.subTest(canal):
                self.assertEqual(self.ejecutar(entrada).returncode, 0)

    def test_should_require_evidence_when_another_role_is_disabled(self):
        self.herdr(False, roles={"qa": False})
        for canal, entrada in self.delegaciones("desarrollador-angular").items():
            with self.subTest(canal):
                self.assertEqual(self.ejecutar(entrada).returncode, 2)

    def catalogo(self, **cambios) -> None:
        catalogo = json.loads((self.raiz / "roles.json").read_text(encoding="utf-8-sig"))
        catalogo.update(cambios)
        (self.raiz / "roles.json").write_text(json.dumps(catalogo), encoding="utf-8")

    def compuertas_con(self, *extra, **requiere_por_id) -> list:
        catalogo = json.loads((self.raiz / "roles.json").read_text(encoding="utf-8-sig"))
        base = [dict(c, requiere=requiere_por_id.get(c["id"].replace("-", "_"), c["requiere"]))
                for c in catalogo["compuertas"]]
        return base + list(extra)

    def test_should_skip_evidence_when_the_implementation_gate_requires_a_disabled_role(self):
        self.catalogo(compuertas=self.compuertas_con(pruebas_antes_de_implementar="revisor"))
        self.herdr(False, roles={"revisor": False})
        self.assertEqual(self.delegar("desarrollador-angular", f"Implementa {REQUERIMIENTO}"), 0)

    def test_should_require_evidence_when_another_phase_8_gate_requires_a_disabled_role(self):
        extra = {"id": "otra", "fase": 8, "requiere": "revisor", "texto": "x"}
        self.catalogo(compuertas=self.compuertas_con(extra, pruebas_antes_de_implementar="pruebas-unitarias"))
        self.herdr(False, roles={"revisor": False})
        self.assertEqual(self.delegar("desarrollador-angular", f"Implementa {REQUERIMIENTO}"), 2)

    def test_should_block_instead_of_failing_when_the_catalog_is_valid_json_but_malformed(self):
        malformados = (
            {"roles": {"qa": True}}, {"roles": []},
            {"roles": {"desarrollador-angular": {"fases": 8, "desactivable": True}}},
            {"compuertas": ["texto"]}, {"compuertas": {}},
            {"compuertas": [{"id": "x", "fase": "8", "requiere": None}]},
            {"compuertas": [{"id": "pruebas-antes-de-implementar", "fase": 8}]},
        )
        base = json.loads((self.raiz / "roles.json").read_text(encoding="utf-8-sig"))
        for cambio in malformados:
            for ajustes in ({}, {"roles": {"qa": False}}):
                with self.subTest(cambio=cambio, ajustes=ajustes):
                    self.catalogo(**{**base, **cambio})
                    self.herdr(False, **ajustes)
                    resultado = self.ejecutar({"tool_name": "Agent", "tool_input": {
                        "subagent_type": "desarrollador-angular", "prompt": "Implementa .specs/mi.proyecto/002-otro"}})
                    self.assertEqual(resultado.returncode, 2, resultado.stderr.decode("utf-8"))

    def test_should_require_evidence_when_the_disabled_role_gates_a_phase_outside_the_role(self):
        self.herdr(False, roles={"revisor": False})
        self.assertEqual(self.delegar("desarrollador-angular", f"Implementa {REQUERIMIENTO}"), 2)

    def test_should_block_factory_roles_when_roles_config_is_invalid(self):
        for otros in AJUSTES_INVALIDOS:
            self.herdr(False, **otros)
            for canal, entrada in self.delegaciones("revisor").items():
                with self.subTest(canal, otros=otros):
                    self.assertEqual(self.ejecutar(entrada).returncode, 2)

    def test_should_explain_invalid_roles_config_when_blocking_factory_roles(self):
        for otros in AJUSTES_INVALIDOS:
            self.herdr(False, **otros)
            for canal, entrada in self.delegaciones("revisor").items():
                with self.subTest(canal, otros=otros):
                    self.assertIn("configuración de roles", self.ejecutar(entrada).stderr.decode("utf-8"))

    def test_should_exempt_orquestador_and_generic_agents_when_roles_config_is_invalid(self):
        for otros in AJUSTES_INVALIDOS:
            self.herdr(False, **otros)
            for rol in ("orquestador", "general-purpose"):
                with self.subTest(rol, otros=otros):
                    self.assertEqual(self.delegar(rol, "x"), 0)

    def test_should_allow_wait_message_when_roles_config_is_invalid(self):
        for otros in AJUSTES_INVALIDOS:
            self.herdr(False, **otros)
            with self.subTest(otros=otros):
                self.assertEqual(self.enviar(f'hc send revisor "{self.mensaje_de_espera()}"'), 0)

    def test_should_allow_unreadable_input_when_input_is_not_parsable(self):
        for entrada in ("", "no es json", "[]", {}, {"toolArgs": "x"}):
            with self.subTest(entrada=entrada):
                self.assertEqual(self.ejecutar(entrada).returncode, 0)


if __name__ == "__main__":
    unittest.main()
