"""Pruebas del hook de protección de evidencias, sobre una copia temporal de la fábrica."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1]
REQUERIMIENTO = ".specs/proyecto/001-requerimiento"
EVIDENCIA = f"{REQUERIMIENTO}/evidencias/pruebas.md"


class EvidenciasTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        (self.raiz / ".hooks").mkdir()
        for script in HOOKS.glob("*.py"):
            shutil.copy(script, self.raiz / ".hooks")
        for relativa in (EVIDENCIA, f"{REQUERIMIENTO}/evidencias/qa/captura.txt", f"{REQUERIMIENTO}/spec.md",
                         f"{REQUERIMIENTO}/plan.md", f"{REQUERIMIENTO}/tasks.md", "docs/evidencias/nota.md"):
            self.crear(self.raiz / relativa)

    def crear(self, ruta: Path) -> None:
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text("previo", encoding="utf-8")

    def ejecutar(self, entrada) -> subprocess.CompletedProcess:
        texto = entrada if isinstance(entrada, str) else json.dumps(entrada)
        return subprocess.run(
            [sys.executable, str(self.raiz / ".hooks" / "proteger_evidencias.py")],
            input=texto.encode("utf-8"), capture_output=True, cwd=tempfile.gettempdir(),
        )

    def codigo(self, ruta: str, cwd: Path | None = None) -> int:
        entrada = {"cwd": str(cwd or self.raiz), "tool_name": "Write", "tool_input": {"file_path": ruta}}
        return self.ejecutar(entrada).returncode

    def test_bloquea_una_evidencia_existente_y_explica_el_motivo(self):
        resultado = self.ejecutar({"tool_input": {"file_path": str(self.raiz / EVIDENCIA)}})
        self.assertEqual(resultado.returncode, 2)
        self.assertIn("evidencia nueva", resultado.stderr.decode("utf-8"))

    def test_bloquea_rutas_relativas_anidadas_con_ambos_separadores_y_puntos(self):
        for ruta in (EVIDENCIA, EVIDENCIA.replace("/", "\\"), f"{REQUERIMIENTO}/evidencias/qa/captura.txt",
                     f"{REQUERIMIENTO}/evidencias/qa/../pruebas.md"):
            with self.subTest(ruta):
                self.assertEqual(self.codigo(ruta), 2)

    def test_bloquea_la_entrada_de_copilot(self):
        argumentos = {"path": str(self.raiz / EVIDENCIA)}
        for valor in (argumentos, json.dumps(argumentos)):
            with self.subTest(type(valor).__name__):
                resultado = self.ejecutar({"cwd": str(self.raiz), "toolName": "edit", "toolArgs": valor})
                self.assertEqual(resultado.returncode, 2)

    def test_permite_crear_una_evidencia_nueva(self):
        for ruta in (f"{REQUERIMIENTO}/evidencias/revision.md", ".specs/proyecto/002-otro/evidencias/pruebas.md"):
            with self.subTest(ruta):
                self.assertEqual(self.codigo(ruta), 0)

    def test_permite_los_demas_artefactos_y_evidencias_ajenas_a_specs(self):
        for ruta in (f"{REQUERIMIENTO}/spec.md", f"{REQUERIMIENTO}/plan.md", f"{REQUERIMIENTO}/tasks.md",
                     "docs/evidencias/nota.md"):
            with self.subTest(ruta):
                self.assertEqual(self.codigo(ruta), 0)

    def test_permite_las_specs_de_fuera_de_la_fabrica(self):
        otro = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, otro)
        self.crear(otro / EVIDENCIA)
        self.assertEqual(self.codigo(str(otro / EVIDENCIA), otro), 0)

    def test_permite_entradas_ilegibles_o_sin_ruta(self):
        for entrada in ("", "no es json", "[]", {"tool_input": {}}, {"toolArgs": "x"}):
            with self.subTest(entrada=entrada):
                self.assertEqual(self.ejecutar(entrada).returncode, 0)


if __name__ == "__main__":
    unittest.main()
