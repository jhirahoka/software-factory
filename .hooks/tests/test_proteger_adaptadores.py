"""Pruebas del hook de protección de adaptadores y de la generación de su configuración."""

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
HOOK = RAIZ / ".hooks" / "proteger_adaptadores.py"
sys.path.insert(0, str(RAIZ / ".agents" / "skills" / "mantenimiento-fabrica" / "scripts"))
sys.dont_write_bytecode = True

import verificar_sincronia  # noqa: E402


def ejecutar(entrada) -> subprocess.CompletedProcess:
    texto = entrada if isinstance(entrada, str) else json.dumps(entrada)
    return subprocess.run(
        [sys.executable, str(HOOK)], input=texto.encode("utf-8"), capture_output=True, cwd=tempfile.gettempdir()
    )


def claude(ruta: str, cwd: Path = RAIZ) -> dict:
    return {"cwd": str(cwd), "tool_name": "Edit", "tool_input": {"file_path": ruta}}


class HookTest(unittest.TestCase):
    PROTEGIDAS = (
        ".claude/agents/devops.md",
        ".claude/skills/flujos-git/SKILL.md",
        ".github/agents/devops.agent.md",
        ".github/skills/nuevo/SKILL.md",
    )

    def test_should_block_the_four_adapter_folders_when_path_is_absolute(self):
        for relativa in self.PROTEGIDAS:
            with self.subTest(relativa):
                self.assertEqual(ejecutar(claude(str(RAIZ / relativa))).returncode, 2)

    def test_should_suggest_regenerar_when_blocking_an_adapter(self):
        for relativa in self.PROTEGIDAS:
            with self.subTest(relativa):
                self.assertIn("--regenerar", ejecutar(claude(str(RAIZ / relativa))).stderr.decode("utf-8"))

    def test_should_block_relative_paths_with_both_separators_and_dots_when_path_is_relative(self):
        for ruta in (".claude/agents/a.md", ".github\\skills\\x\\SKILL.md", ".agents/../.claude/agents/a.md"):
            with self.subTest(ruta):
                self.assertEqual(ejecutar(claude(ruta)).returncode, 2)

    def test_should_resolve_relative_path_against_cwd_when_path_is_relative(self):
        self.assertEqual(ejecutar(claude("a.md", RAIZ / ".claude" / "agents")).returncode, 2)

    def test_should_block_copilot_entry_when_it_targets_an_adapter(self):
        argumentos = {"path": str(RAIZ / ".github/agents/devops.agent.md")}
        for valor in (argumentos, json.dumps(argumentos)):
            with self.subTest(type(valor).__name__):
                resultado = ejecutar({"cwd": str(RAIZ), "toolName": "edit", "toolArgs": valor})
                self.assertEqual(resultado.returncode, 2)

    def test_should_block_when_path_is_given_as_file_path_camel_case(self):
        ruta = str(RAIZ / ".claude/agents/devops.md")
        self.assertEqual(ejecutar({"cwd": str(RAIZ), "tool_input": {"filePath": ruta}}).returncode, 2)

    def test_should_allow_sources_and_other_files_when_edited(self):
        for ruta in (".agents/devops.agent.md", ".agents/skills/flujos-git/SKILL.md", "README.md",
                     ".claude/settings.json", ".claude/agents-notas.md"):
            with self.subTest(ruta):
                self.assertEqual(ejecutar(claude(ruta)).returncode, 0)

    def test_should_allow_adapters_of_projects_outside_the_factory_when_edited(self):
        otro = Path(tempfile.gettempdir()) / "otro-proyecto"
        self.assertEqual(ejecutar(claude(str(otro / ".claude/agents/a.md"), otro)).returncode, 0)

    def test_should_allow_unreadable_or_pathless_input_when_no_path_is_found(self):
        for entrada in ("", "no es json", "[]", {"tool_input": {}}, {"toolArgs": "x"}):
            with self.subTest(entrada=entrada):
                self.assertEqual(ejecutar(entrada).returncode, 0)


class ConfiguracionTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        (self.raiz / ".hooks").mkdir()
        for script in HOOK.parent.glob("*.py"):
            shutil.copy(script, self.raiz / ".hooks")
        self.claude = self.raiz / ".claude" / "settings.json"
        self.copilot = self.raiz / ".github" / "hooks" / "proteger-adaptadores.json"
        self.evidencias = self.copilot.with_name("proteger-evidencias.json")
        self.sincronia = self.copilot.with_name("comprobar-sincronia.json")
        self.contexto = self.copilot.with_name("cargar-contexto.json")

    def verificar(self, regenerar: bool = False) -> list[str]:
        with contextlib.redirect_stdout(io.StringIO()):
            return verificar_sincronia.verificar_hooks(self.raiz, regenerar)

    def generar(self) -> None:
        self.verificar(regenerar=True)

    def leer(self, archivo: Path) -> dict:
        return json.loads(archivo.read_text(encoding="utf-8"))

    def hooks_de_claude(self) -> dict:
        return self.leer(self.claude)["hooks"]

    def test_should_report_eight_missing_configurations_when_nothing_is_generated(self):
        self.assertEqual(len(self.verificar()), 8)

    def test_should_return_no_problems_after_regenerating_when_config_is_missing(self):
        self.assertEqual(self.verificar(regenerar=True), [])

    def test_should_return_no_problems_when_checked_again_after_regenerating(self):
        self.generar()
        self.assertEqual(self.verificar(), [])

    def test_should_match_edit_or_write_in_claude_settings_when_generated(self):
        self.generar()
        self.assertIn("Edit|Write", self.claude.read_text(encoding="utf-8"))

    def test_should_declare_pre_tool_use_in_copilot_when_generated(self):
        self.generar()
        self.assertIn("preToolUse", self.copilot.read_text(encoding="utf-8"))

    def test_should_run_proteger_evidencias_in_claude_when_generated(self):
        self.generar()
        self.assertIn("proteger_evidencias.py", self.claude.read_text(encoding="utf-8"))

    def test_should_run_proteger_evidencias_in_copilot_when_generated(self):
        self.generar()
        self.assertIn("proteger_evidencias.py", self.evidencias.read_text(encoding="utf-8"))

    def test_should_declare_post_tool_use_sync_check_in_claude_when_generated(self):
        self.generar()
        self.assertIn("PostToolUse", self.hooks_de_claude())

    def test_should_match_edit_or_write_for_the_post_tool_use_group_when_generated(self):
        self.generar()
        [posterior] = self.hooks_de_claude()["PostToolUse"]
        self.assertEqual(posterior["matcher"], "Edit|Write")

    def test_should_run_comprobar_sincronia_when_editing_in_claude(self):
        self.generar()
        [posterior] = self.hooks_de_claude()["PostToolUse"]
        sincronia, _ = [h["command"] for h in posterior["hooks"]]
        self.assertIn("comprobar_sincronia.py", sincronia)

    def test_should_run_validar_proyectos_when_editing_in_claude(self):
        self.generar()
        [posterior] = self.hooks_de_claude()["PostToolUse"]
        _, proyectos = [h["command"] for h in posterior["hooks"]]
        self.assertIn("validar_proyectos.py", proyectos)

    def test_should_declare_four_pre_tool_use_hooks_in_claude_when_generated(self):
        self.generar()
        previos = [h["command"] for entrada in self.hooks_de_claude()["PreToolUse"] for h in entrada["hooks"]]
        self.assertEqual(len(previos), 4)

    def test_should_order_pre_tool_use_hooks_in_claude_when_generated(self):
        self.generar()
        previos = [h["command"] for entrada in self.hooks_de_claude()["PreToolUse"] for h in entrada["hooks"]]
        for indice, script in enumerate(("proteger_adaptadores.py", "proteger_evidencias.py",
                                         "limitar_por_rol.py", "compuerta_delegacion.py")):
            with self.subTest(script):
                self.assertIn(script, previos[indice])

    def test_should_declare_post_tool_use_sync_check_in_copilot_when_generated(self):
        self.generar()
        self.assertEqual(list(self.leer(self.sincronia)["hooks"]), ["postToolUse"])

    def test_should_match_edit_create_or_apply_patch_in_copilot_when_generated(self):
        self.generar()
        [entrada] = self.leer(self.sincronia)["hooks"]["postToolUse"]
        self.assertEqual(entrada["matcher"], "edit|create|apply_patch")

    def test_should_run_comprobar_sincronia_in_copilot_for_each_shell_when_generated(self):
        self.generar()
        [entrada] = self.leer(self.sincronia)["hooks"]["postToolUse"]
        for shell in ("bash", "powershell"):
            with self.subTest(shell):
                self.assertIn(".hooks/comprobar_sincronia.py", entrada[shell])

    def test_should_declare_pre_tool_use_in_copilot_files_when_generated(self):
        self.generar()
        for previo in (self.copilot, self.evidencias):
            with self.subTest(previo.name):
                self.assertEqual(list(self.leer(previo)["hooks"]), ["preToolUse"])

    def test_should_declare_session_start_in_claude_when_generated(self):
        self.generar()
        self.assertIn("SessionStart", self.hooks_de_claude())

    def test_should_declare_session_start_without_matcher_when_generated(self):
        self.generar()
        [inicio] = self.hooks_de_claude()["SessionStart"]
        self.assertEqual(list(inicio), ["hooks"])

    def test_should_run_cargar_contexto_at_session_start_in_claude_when_generated(self):
        self.generar()
        [inicio] = self.hooks_de_claude()["SessionStart"]
        [comando] = [h["command"] for h in inicio["hooks"]]
        self.assertIn("cargar_contexto.py", comando)

    def test_should_declare_session_start_in_copilot_when_generated(self):
        self.generar()
        self.assertEqual(list(self.leer(self.contexto)["hooks"]), ["sessionStart"])

    def test_should_not_set_matcher_for_copilot_session_start_when_generated(self):
        self.generar()
        [entrada] = self.leer(self.contexto)["hooks"]["sessionStart"]
        self.assertNotIn("matcher", entrada)

    def test_should_run_cargar_contexto_for_each_shell_in_copilot_when_generated(self):
        self.generar()
        [entrada] = self.leer(self.contexto)["hooks"]["sessionStart"]
        for shell in ("bash", "powershell"):
            with self.subTest(shell):
                self.assertIn(".hooks/cargar_contexto.py", entrada[shell])

    def test_should_report_one_problem_when_copilot_config_is_altered(self):
        self.generar()
        self.copilot.write_text("{}", encoding="utf-8")
        self.assertEqual(len(self.verificar()), 1)

    def test_should_repair_an_altered_config_when_regenerated(self):
        self.generar()
        self.copilot.write_text("{}", encoding="utf-8")
        self.verificar(regenerar=True)
        self.assertEqual(self.verificar(), [])

    def test_should_keep_permissions_in_claude_settings_when_regenerated(self):
        self.claude.parent.mkdir()
        self.claude.write_text('{"permissions": {"allow": ["Read"]}}', encoding="utf-8")
        self.verificar(regenerar=True)
        self.assertEqual(self.leer(self.claude)["permissions"], {"allow": ["Read"]})

    def test_should_add_hooks_to_claude_settings_when_regenerated_with_other_keys(self):
        self.claude.parent.mkdir()
        self.claude.write_text('{"permissions": {"allow": ["Read"]}}', encoding="utf-8")
        self.verificar(regenerar=True)
        self.assertIn("hooks", self.leer(self.claude))

    def test_should_report_one_problem_when_claude_settings_is_invalid_json(self):
        self.claude.parent.mkdir()
        self.claude.write_text("{roto", encoding="utf-8")
        self.assertEqual(len(self.verificar(regenerar=True)), 1)

    def test_should_not_overwrite_invalid_claude_settings_when_regenerated(self):
        self.claude.parent.mkdir()
        self.claude.write_text("{roto", encoding="utf-8")
        self.verificar(regenerar=True)
        self.assertEqual(self.claude.read_text(encoding="utf-8"), "{roto")

    def test_should_report_one_problem_and_skip_generation_when_a_script_is_missing(self):
        for nombre in ("comun.py", "proteger_adaptadores.py", "proteger_evidencias.py", "comprobar_sincronia.py",
                       "validar_proyectos.py", "cargar_contexto.py", "limitar_por_rol.py",
                       "compuerta_delegacion.py"):
            with self.subTest(nombre):
                script = self.raiz / ".hooks" / nombre
                contenido = script.read_bytes() if script.exists() else b""
                script.unlink(missing_ok=True)
                self.assertEqual(len(self.verificar(regenerar=True)), 1)
                script.write_bytes(contenido)

    def test_should_not_create_claude_settings_when_a_script_is_missing(self):
        for nombre in ("comun.py", "proteger_adaptadores.py", "proteger_evidencias.py", "comprobar_sincronia.py",
                       "validar_proyectos.py", "cargar_contexto.py", "limitar_por_rol.py",
                       "compuerta_delegacion.py"):
            with self.subTest(nombre):
                script = self.raiz / ".hooks" / nombre
                contenido = script.read_bytes() if script.exists() else b""
                script.unlink(missing_ok=True)
                self.verificar(regenerar=True)
                self.assertFalse(self.claude.exists())
                script.write_bytes(contenido)


class ComandoClaudeTest(unittest.TestCase):
    """Copilot también ejecuta `.claude/settings.json`: en PowerShell y quizá sin CLAUDE_PROJECT_DIR."""

    SHELLS = [s for s in ("powershell", "pwsh", "bash") if shutil.which(s) and (s != "bash" or os.name != "nt")]

    def ejecutar_comandos(self, ruta: str, cwd: Path, entorno: dict) -> dict:
        grupos = [g for evento in verificar_sincronia.HOOKS_CLAUDE.values() for g in evento]
        comandos = [h["command"] for g in grupos for h in g["hooks"]]
        codigos = {}
        for shell in self.SHELLS:
            for comando in comandos:
                bandera, final = ("-c", "") if shell == "bash" else ("-Command", "; exit $LASTEXITCODE")
                codigos[shell, comando] = subprocess.run(
                    [shell, "-NoProfile", bandera, comando + final] if bandera == "-Command" else [shell, bandera, comando],
                    input=json.dumps(claude(ruta)).encode("utf-8"), capture_output=True, cwd=cwd, env=entorno,
                ).returncode
        return codigos

    def entorno(self, **extra) -> dict:
        return {**{k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", "FACTORY_ROL")}, **extra}

    def test_should_allow_normal_edits_without_project_dir_when_running_in_any_shell(self):
        codigos = self.ejecutar_comandos("AGENTS.md", RAIZ, self.entorno())
        self.assertEqual(set(codigos.values()), {0}, codigos)

    def test_should_block_adapters_from_any_directory_when_project_dir_is_set(self):
        codigos = self.ejecutar_comandos(
            ".claude/agents/devops.md", Path(tempfile.gettempdir()), self.entorno(CLAUDE_PROJECT_DIR=str(RAIZ))
        )
        bloqueos = {clave: c for clave, c in codigos.items() if "proteger_adaptadores" in clave[1]}
        self.assertEqual(set(bloqueos.values()), {2}, codigos)

    def test_should_declare_one_session_start_hook_when_loading_context(self):
        grupos = verificar_sincronia.HOOKS_CLAUDE.get("SessionStart", [])
        self.assertEqual(len([h for g in grupos for h in g["hooks"]]), 1)

    def test_should_exit_zero_when_loading_context_from_any_directory(self):
        grupos = verificar_sincronia.HOOKS_CLAUDE.get("SessionStart", [])
        comandos = [h["command"] for g in grupos for h in g["hooks"]]
        for shell in self.SHELLS:
            with self.subTest(shell):
                resultado = subprocess.run(
                    [shell, "-NoProfile", "-Command" if shell != "bash" else "-c", comandos[0]],
                    input=b"{}", capture_output=True, cwd=tempfile.gettempdir(),
                    env=self.entorno(CLAUDE_PROJECT_DIR=str(RAIZ)),
                )
                self.assertEqual(resultado.returncode, 0)

    def test_should_print_herdr_state_when_loading_context_from_any_directory(self):
        grupos = verificar_sincronia.HOOKS_CLAUDE.get("SessionStart", [])
        comandos = [h["command"] for g in grupos for h in g["hooks"]]
        for shell in self.SHELLS:
            with self.subTest(shell):
                resultado = subprocess.run(
                    [shell, "-NoProfile", "-Command" if shell != "bash" else "-c", comandos[0]],
                    input=b"{}", capture_output=True, cwd=tempfile.gettempdir(),
                    env=self.entorno(CLAUDE_PROJECT_DIR=str(RAIZ)),
                )
                self.assertIn(b"herdr.enabled=", resultado.stdout)


if __name__ == "__main__":
    unittest.main()
