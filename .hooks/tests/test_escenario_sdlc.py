"""Escenario SDLC idéntico con `herdr.enabled` en false y en true: mismas fases, compuertas y bloqueos.

Cada modo delega por su canal (agente de sesión o `hc send`) y la compuerta debe decidir igual.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

FABRICA = Path(__file__).resolve().parents[2]
REQUERIMIENTO = ".specs/proyecto/001-requerimiento"
CON_PREGUNTAS = "# Spec\n\n## Preguntas abiertas\n\n- ¿Qué hacer?\n"
SIN_PREGUNTAS = "# Spec\n\n## Preguntas abiertas\n\nNinguna.\n"


class EscenarioSdlcTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        shutil.copytree(FABRICA / ".hooks", self.raiz / ".hooks", ignore=shutil.ignore_patterns("tests", "__pycache__"))
        shutil.copytree(FABRICA / ".agents", self.raiz / ".agents", ignore=shutil.ignore_patterns("skills"))
        shutil.copy(FABRICA / "roles.json", self.raiz / "roles.json")
        self.carpeta = self.raiz / REQUERIMIENTO
        (self.carpeta / "evidencias").mkdir(parents=True)

    def configurar(self, herdr: bool, pruebas: bool) -> None:
        ajustes = json.loads((FABRICA / "settings.json").read_text(encoding="utf-8"))
        ajustes["herdr"]["enabled"] = herdr
        ajustes["roles"]["pruebas-unitarias"] = pruebas
        (self.raiz / "settings.json").write_text(json.dumps(ajustes), encoding="utf-8")

    def delegar(self, herdr: bool, rol: str) -> bool:
        """True si la compuerta permite delegar `rol` por el canal del modo."""
        encargo = f"Trabaja en {REQUERIMIENTO}"
        if herdr:
            entrada = {"tool_name": "Bash", "tool_input": {"command": f'hc send {rol} "{encargo}"'}}
        else:
            entrada = {"tool_name": "Agent", "tool_input": {"subagent_type": rol, "prompt": encargo}}
        resultado = subprocess.run(
            [sys.executable, str(self.raiz / ".hooks" / "compuerta_delegacion.py")],
            input=json.dumps(entrada).encode("utf-8"), capture_output=True, cwd=tempfile.gettempdir(),
        )
        return resultado.returncode == 0

    def escenario(self, herdr: bool, pruebas: bool) -> list[tuple[str, bool]]:
        """Recorre las fases y devuelve (paso, permitido) en orden."""
        self.configurar(herdr, pruebas)
        spec, evidencia = self.carpeta / "spec.md", self.carpeta / "evidencias" / "pruebas-unitarias.md"
        spec.unlink(missing_ok=True)
        evidencia.unlink(missing_ok=True)
        pasos = [("arquitecto sin spec", self.delegar(herdr, "arquitecto"))]
        spec.write_text(CON_PREGUNTAS, encoding="utf-8")
        pasos.append(("arquitecto con preguntas abiertas", self.delegar(herdr, "arquitecto")))
        spec.write_text(SIN_PREGUNTAS, encoding="utf-8")
        pasos.append(("arquitecto con spec aclarada", self.delegar(herdr, "arquitecto")))
        pasos.append(("pruebas-unitarias", self.delegar(herdr, "pruebas-unitarias")))
        pasos.append(("desarrollador sin pruebas", self.delegar(herdr, "desarrollador-angular")))
        evidencia.write_text("x", encoding="utf-8")
        pasos.append(("desarrollador con pruebas", self.delegar(herdr, "desarrollador-angular")))
        pasos.append(("revisor", self.delegar(herdr, "revisor")))
        return pasos

    def test_mismas_decisiones_en_ambos_modos(self):
        for pruebas in (True, False):
            with self.subTest(pruebas_unitarias=pruebas):
                self.assertEqual(self.escenario(False, pruebas), self.escenario(True, pruebas))

    def test_resultado_esperado_con_pruebas_activas(self):
        esperado = [False, False, True, True, False, True, True]
        self.assertEqual([ok for _, ok in self.escenario(False, True)], esperado)

    def test_con_pruebas_desactivadas_se_omite_su_fase_y_su_compuerta(self):
        esperado = [False, False, True, False, True, True, True]
        self.assertEqual([ok for _, ok in self.escenario(True, False)], esperado)


if __name__ == "__main__":
    unittest.main()
