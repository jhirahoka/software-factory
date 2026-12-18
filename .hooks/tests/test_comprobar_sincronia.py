"""Pruebas del hook que comprueba la sincronía tras editar, sobre una copia temporal de la fábrica."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
VERIFICADOR = ".agents/skills/mantenimiento-fabrica/scripts/verificar_sincronia.py"
ENLACE_ROTO = "no-existe-señal.md"
VIGILADAS = ("README.md", ".agents/nuevo.md", ".agents/skills/nuevo/SKILL.md", "guides/nueva.md", "settings.json")
ILEGIBLES = ("", "no es json", "[]", {"tool_input": {}}, {"toolArgs": "x"})


class SincroniaTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        (self.raiz / ".hooks").mkdir()
        for script in (RAIZ / ".hooks").glob("*.py"):
            shutil.copy(script, self.raiz / ".hooks")
        (self.raiz / VERIFICADOR).parent.mkdir(parents=True)
        shutil.copy(RAIZ / VERIFICADOR, self.raiz / VERIFICADOR)
        (self.raiz / "README.md").write_text("# Fábrica\n\n## Agentes\n", encoding="utf-8")
        subprocess.run(
            [sys.executable, str(self.raiz / VERIFICADOR), "--regenerar"], capture_output=True, check=False
        )

    def romper(self) -> None:
        (self.raiz / "roto.md").write_text(f"[roto]({ENLACE_ROTO})\n", encoding="utf-8")

    def ejecutar(self, entrada) -> subprocess.CompletedProcess:
        texto = entrada if isinstance(entrada, str) else json.dumps(entrada)
        return subprocess.run(
            [sys.executable, str(self.raiz / ".hooks" / "comprobar_sincronia.py")],
            input=texto.encode("utf-8"), capture_output=True, cwd=tempfile.gettempdir(),
        )

    def claude(self, ruta: str, cwd: Path | None = None) -> dict:
        return {"cwd": str(cwd or self.raiz), "tool_name": "Edit", "tool_input": {"file_path": ruta}}

    def copilot(self, ruta: str) -> list[dict]:
        argumentos = {"path": ruta}
        return [{"cwd": str(self.raiz), "toolName": "edit", "toolArgs": v} for v in (argumentos, json.dumps(argumentos))]

    def assert_silencio(self, entrada) -> None:
        resultado = self.ejecutar(entrada)
        self.assertEqual((resultado.returncode, resultado.stdout, resultado.stderr), (0, b"", b""))

    def crear_agente(self) -> Path:
        agente = self.raiz / ".agents" / "nuevo.agent.md"
        agente.parent.mkdir(exist_ok=True)
        agente.write_text("---\nname: nuevo\ndescription: d\n---\n\nRegla.\n", encoding="utf-8")
        (self.raiz / "README.md").write_text("# Fábrica\n\n## Agentes\n\n| `nuevo` | x |\n", encoding="utf-8")
        return agente

    def test_should_return_code_2_when_claude_edits_a_watched_path_with_a_broken_link(self):
        self.romper()
        for relativa in VIGILADAS:
            for ruta in (relativa, str(self.raiz / relativa)):
                with self.subTest(ruta):
                    self.assertEqual(self.ejecutar(self.claude(ruta)).returncode, 2)

    def test_should_report_the_broken_link_in_stderr_when_claude_edits_a_watched_path(self):
        self.romper()
        for relativa in VIGILADAS:
            for ruta in (relativa, str(self.raiz / relativa)):
                with self.subTest(ruta):
                    self.assertIn(ENLACE_ROTO, self.ejecutar(self.claude(ruta)).stderr.decode("utf-8"))

    def test_should_resolve_relative_path_against_cwd_when_edited_path_is_relative(self):
        self.romper()
        self.assertEqual(self.ejecutar(self.claude("nueva.md", self.raiz / "guides")).returncode, 2)

    def test_should_report_broken_link_in_stderr_when_relative_path_is_edited(self):
        self.romper()
        salida = self.ejecutar(self.claude("nueva.md", self.raiz / "guides")).stderr.decode("utf-8")
        self.assertIn(ENLACE_ROTO, salida)

    def test_should_return_code_0_when_copilot_edits_a_watched_path_with_a_broken_link(self):
        self.romper()
        for entrada in self.copilot(str(self.raiz / "README.md")):
            with self.subTest(type(entrada["toolArgs"]).__name__):
                self.assertEqual(self.ejecutar(entrada).returncode, 0)

    def test_should_print_a_single_json_object_when_copilot_gets_a_warning(self):
        self.romper()
        for entrada in self.copilot(str(self.raiz / "README.md")):
            with self.subTest(type(entrada["toolArgs"]).__name__):
                salida = json.loads(self.ejecutar(entrada).stdout.decode("utf-8"))
                self.assertEqual(list(salida), ["additionalContext"])

    def test_should_include_the_broken_link_in_additional_context_when_copilot_gets_a_warning(self):
        self.romper()
        for entrada in self.copilot(str(self.raiz / "README.md")):
            with self.subTest(type(entrada["toolArgs"]).__name__):
                salida = json.loads(self.ejecutar(entrada).stdout.decode("utf-8"))
                self.assertIn(ENLACE_ROTO, salida["additionalContext"])

    def test_should_stay_silent_when_there_are_no_problems(self):
        ruta = str(self.raiz / "README.md")
        for entrada in (self.claude(ruta), *self.copilot(ruta)):
            with self.subTest(entrada=entrada):
                self.assert_silencio(entrada)

    def test_should_regenerate_adapters_when_an_agent_is_edited(self):
        agente = self.crear_agente()
        self.ejecutar(self.claude(str(agente)))
        for relativa in (".claude/agents/nuevo.md", ".github/agents/nuevo.agent.md"):
            with self.subTest(relativa):
                self.assertIn("Regla.", (self.raiz / relativa).read_text(encoding="utf-8"))

    def test_should_stay_silent_when_an_agent_is_edited_and_adapters_are_regenerated(self):
        agente = self.crear_agente()
        self.assert_silencio(self.claude(str(agente)))

    def test_should_stay_silent_when_copilot_edits_an_agent_and_adapters_are_regenerated(self):
        agente = self.crear_agente()
        self.assert_silencio(self.copilot(str(agente))[0])

    def test_should_regenerate_readme_tables_when_roles_json_is_edited(self):
        (self.raiz / ".agents").mkdir(exist_ok=True)
        (self.raiz / ".agents" / "uno.agent.md").write_text("---\nname: uno\ndescription: d\n---\n", encoding="utf-8")
        (self.raiz / "roles.json").write_text(
            json.dumps({"roles": {"uno": {"fases": [1, 2], "desactivable": False}}}), encoding="utf-8"
        )
        (self.raiz / "README.md").write_text(
            "## Agentes\n\n<!-- generado:agentes -->\n| Agente | Fases | Rol |\n|---|---|---|\n"
            "| `uno` | 9 | Hace algo. |\n<!-- /generado:agentes -->\n",
            encoding="utf-8",
        )
        self.assert_silencio(self.claude("roles.json"))
        self.assertIn("| `uno` | 1–2 | Hace algo. |", (self.raiz / "README.md").read_text(encoding="utf-8"))

    def test_should_regenerate_adapters_when_an_agent_content_changes(self):
        agente = self.crear_agente()
        self.ejecutar(self.claude(str(agente)))
        agente.write_text(agente.read_text(encoding="utf-8") + "Otra regla.\n", encoding="utf-8")
        self.ejecutar(self.copilot(str(agente))[0])
        for relativa in (".claude/agents/nuevo.md", ".github/agents/nuevo.agent.md"):
            with self.subTest(relativa):
                self.assertIn("Otra regla.", (self.raiz / relativa).read_text(encoding="utf-8"))

    def test_should_regenerate_skill_adapter_when_a_skill_is_created(self):
        skill = self.raiz / ".agents" / "skills" / "otro" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("---\nname: otro\ndescription: d\n---\n", encoding="utf-8")
        self.ejecutar(self.claude(str(skill)))
        self.assertTrue((self.raiz / ".claude" / "skills" / "otro" / "SKILL.md").exists())

    def test_should_return_code_2_when_documentation_is_edited_and_an_adapter_is_missing(self):
        self.crear_agente()
        self.assertEqual(self.ejecutar(self.claude(str(self.raiz / "README.md"))).returncode, 2)

    def test_should_report_missing_adapter_when_documentation_is_edited(self):
        self.crear_agente()
        self.assertIn("falta adaptador", self.ejecutar(self.claude(str(self.raiz / "README.md"))).stderr.decode("utf-8"))

    def test_should_not_regenerate_adapters_when_documentation_is_edited(self):
        self.crear_agente()
        self.ejecutar(self.claude(str(self.raiz / "README.md")))
        self.assertFalse((self.raiz / ".claude" / "agents" / "nuevo.md").exists())

    def test_should_ignore_unwatched_paths_when_edited(self):
        self.romper()
        for ruta in ("roto.md", "AGENTS.md", "docs/README.md", ".agents-notas.md", "guides.md",
                     ".claude/settings.json", ".agents/../otro.md"):
            for entrada in (self.claude(ruta), *self.copilot(ruta)):
                with self.subTest(entrada=entrada):
                    self.assert_silencio(entrada)

    def test_should_ignore_paths_outside_the_factory_when_edited(self):
        self.romper()
        otro = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, otro)
        for relativa in VIGILADAS:
            with self.subTest(relativa):
                self.assert_silencio(self.claude(str(otro / relativa), otro))

    def test_should_stay_silent_when_input_is_unreadable_or_has_no_path(self):
        self.romper()
        for entrada in ILEGIBLES:
            with self.subTest(entrada=entrada):
                self.assert_silencio(entrada)


if __name__ == "__main__":
    unittest.main()
