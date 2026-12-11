"""Pruebas de la compuerta de delegación, sobre una copia temporal de la fábrica."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1]
REQUERIMIENTO = ".specs/mi.proyecto/001-requerimiento"
SPEC = "# Spec\n\n## Preguntas abiertas\n\nNinguna.\n"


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

    def test_permite_planificar_sin_preguntas_abiertas(self):
        for texto in (SPEC, SPEC.replace("\n", "\r\n"), "﻿" + SPEC, SPEC + "\n## Notas\n\n¿algo?\n"):
            with self.subTest(texto=texto):
                self.spec(texto)
                self.assertEqual(self.planificar(), 0)

    def test_bloquea_planificar_con_preguntas_abiertas_o_sin_marcador(self):
        for texto in (SPEC.replace("Ninguna.", "- ¿Quién aprueba?"), SPEC.replace("Ninguna.", "Ninguna.\n- ¿Y?"),
                      SPEC.replace("Ninguna.", ""), "# Spec\n\nNinguna.\n"):
            with self.subTest(texto=texto):
                self.spec(texto)
                self.assertEqual(self.planificar(), 2)

    def test_bloquea_implementar_sin_evidencia_de_pruebas_y_lo_explica(self):
        self.evidencia("revision.md")
        entrada = {"tool_input": {"subagent_type": "desarrollador-angular", "prompt": f"Implementa {REQUERIMIENTO}"}}
        resultado = self.ejecutar(entrada)
        self.assertEqual(resultado.returncode, 2)
        self.assertIn("pruebas-unitarias", resultado.stderr.decode("utf-8"))

    def test_permite_implementar_con_evidencia_de_pruebas(self):
        self.evidencia("pruebas-unitarias-rojo.md")
        self.assertEqual(self.delegar("desarrollador-angular", f"Implementa {REQUERIMIENTO}"), 0)

    def test_reconoce_la_ruta_absoluta_con_cualquier_separador_y_puntuacion(self):
        absoluta = str(self.carpeta)
        for ruta in (absoluta, absoluta.replace("\\", "/"), f"`{REQUERIMIENTO}/spec.md`.",
                     REQUERIMIENTO.replace("/", "\\") + "\\", f"({REQUERIMIENTO})."):
            with self.subTest(ruta):
                self.assertEqual(self.delegar("arquitecto", f"Planifica {ruta}"), 0)

    def test_bloquea_sin_ruta_o_con_una_carpeta_inexistente(self):
        for prompt in ("Planifica el login", "Planifica .specs/", "Planifica .specs/mi.proyecto/002-otro",
                       f"Planifica {REQUERIMIENTO} y .specs/mi.proyecto/002-otro"):
            for rol in ("arquitecto", "desarrollador-angular"):
                with self.subTest(prompt, rol=rol):
                    self.assertEqual(self.delegar(rol, prompt), 2)

    def test_no_comprueba_otros_roles(self):
        for rol in ("pruebas-unitarias", "revisor", "general-purpose", None):
            with self.subTest(rol):
                self.assertEqual(self.delegar(rol, "sin ruta"), 0)

    def test_aplica_la_compuerta_a_la_entrada_de_copilot(self):
        for prompt, esperado in (("sin ruta", 2), (f"Planifica {REQUERIMIENTO}", 0)):
            argumentos = {"agent_type": "arquitecto", "prompt": prompt}
            for valor in (argumentos, json.dumps(argumentos)):
                with self.subTest(prompt, tipo=type(valor).__name__):
                    resultado = self.ejecutar({"toolName": "task", "toolArgs": valor})
                    self.assertEqual(resultado.returncode, esperado)

    def test_permite_entradas_ilegibles(self):
        for entrada in ("", "no es json", "[]", {}, {"toolArgs": "x"}):
            with self.subTest(entrada=entrada):
                self.assertEqual(self.ejecutar(entrada).returncode, 0)


if __name__ == "__main__":
    unittest.main()
