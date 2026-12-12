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

    def assert_avisa_a_claude(self, entrada) -> None:
        resultado = self.ejecutar(entrada)
        self.assertEqual(resultado.returncode, 2)
        self.assertIn(ENLACE_ROTO, resultado.stderr.decode("utf-8"))

    def test_avisa_a_claude_al_editar_una_ruta_vigilada(self):
        self.romper()
        for relativa in VIGILADAS:
            for ruta in (relativa, str(self.raiz / relativa)):
                with self.subTest(ruta):
                    self.assert_avisa_a_claude(self.claude(ruta))

    def test_resuelve_la_ruta_relativa_contra_cwd(self):
        self.romper()
        self.assert_avisa_a_claude(self.claude("nueva.md", self.raiz / "guides"))

    def test_avisa_a_copilot_con_un_unico_objeto_json(self):
        self.romper()
        for entrada in self.copilot(str(self.raiz / "README.md")):
            with self.subTest(type(entrada["toolArgs"]).__name__):
                resultado = self.ejecutar(entrada)
                self.assertEqual(resultado.returncode, 0)
                salida = json.loads(resultado.stdout.decode("utf-8"))
                self.assertEqual(list(salida), ["additionalContext"])
                self.assertIn(ENLACE_ROTO, salida["additionalContext"])

    def test_calla_sin_problemas(self):
        ruta = str(self.raiz / "README.md")
        for entrada in (self.claude(ruta), *self.copilot(ruta)):
            with self.subTest(entrada=entrada):
                self.assert_silencio(entrada)

    def crear_agente(self) -> Path:
        agente = self.raiz / ".agents" / "nuevo.agent.md"
        agente.parent.mkdir(exist_ok=True)
        agente.write_text("---\nname: nuevo\ndescription: d\n---\n\nRegla.\n", encoding="utf-8")
        (self.raiz / "README.md").write_text("# Fábrica\n\n## Agentes\n\n| `nuevo` | x |\n", encoding="utf-8")
        return agente

    def test_regenera_los_adaptadores_al_editar_un_agente(self):
        agente = self.crear_agente()
        adaptadores = (".claude/agents/nuevo.md", ".github/agents/nuevo.agent.md")
        self.assert_silencio(self.claude(str(agente)))
        for relativa in adaptadores:
            self.assertIn("Regla.", (self.raiz / relativa).read_text(encoding="utf-8"))
        agente.write_text(agente.read_text(encoding="utf-8") + "Otra regla.\n", encoding="utf-8")
        self.assert_silencio(self.copilot(str(agente))[0])
        for relativa in adaptadores:
            self.assertIn("Otra regla.", (self.raiz / relativa).read_text(encoding="utf-8"))

    def test_regenera_los_adaptadores_al_crear_un_skill(self):
        skill = self.raiz / ".agents" / "skills" / "otro" / "SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text("---\nname: otro\ndescription: d\n---\n", encoding="utf-8")
        self.ejecutar(self.claude(str(skill)))
        self.assertTrue((self.raiz / ".claude" / "skills" / "otro" / "SKILL.md").exists())

    def test_no_regenera_al_editar_la_documentacion(self):
        self.crear_agente()
        resultado = self.ejecutar(self.claude(str(self.raiz / "README.md")))
        self.assertEqual(resultado.returncode, 2)
        self.assertIn("falta adaptador", resultado.stderr.decode("utf-8"))
        self.assertFalse((self.raiz / ".claude" / "agents" / "nuevo.md").exists())

    def test_ignora_las_rutas_no_vigiladas(self):
        self.romper()
        for ruta in ("roto.md", "AGENTS.md", "docs/README.md", ".agents-notas.md", "guides.md",
                     ".claude/settings.json", ".agents/../otro.md"):
            for entrada in (self.claude(ruta), *self.copilot(ruta)):
                with self.subTest(entrada=entrada):
                    self.assert_silencio(entrada)

    def test_ignora_las_rutas_de_fuera_de_la_fabrica(self):
        self.romper()
        otro = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, otro)
        for relativa in VIGILADAS:
            with self.subTest(relativa):
                self.assert_silencio(self.claude(str(otro / relativa), otro))

    def test_ignora_las_entradas_ilegibles_o_sin_ruta(self):
        self.romper()
        for entrada in ILEGIBLES:
            with self.subTest(entrada=entrada):
                self.assert_silencio(entrada)


if __name__ == "__main__":
    unittest.main()
