"""Los hooks leen las rutas del texto de `apply_patch`, sobre una copia temporal de la fábrica."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
VERIFICADOR = ".agents/skills/mantenimiento-fabrica/scripts/verificar_sincronia.py"
ADAPTADOR = ".claude/agents/devops.md"
EVIDENCIA = ".specs/proyecto/001-requerimiento/evidencias/pruebas.md"


def parche(*cabeceras: str) -> str:
    return "*** Begin Patch\n" + "".join(f"{c}\n@@\n+línea\n" for c in cabeceras) + "*** End Patch\n"


class ApplyPatchTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        (self.raiz / ".hooks").mkdir()
        for script in (RAIZ / ".hooks").glob("*.py"):
            shutil.copy(script, self.raiz / ".hooks")
        (self.raiz / VERIFICADOR).parent.mkdir(parents=True)
        shutil.copy(RAIZ / VERIFICADOR, self.raiz / VERIFICADOR)
        (self.raiz / EVIDENCIA).parent.mkdir(parents=True)
        (self.raiz / EVIDENCIA).write_text("previo", encoding="utf-8")

    def entradas(self, texto: str) -> list[dict]:
        """Formas en que puede llegar el parche: texto directo o dentro de un objeto."""
        cwd = str(self.raiz)
        return [
            {"cwd": cwd, "toolName": "apply_patch", "toolArgs": texto},
            {"cwd": cwd, "toolName": "apply_patch", "toolArgs": json.dumps(texto)},
            {"cwd": cwd, "tool_name": "Edit", "tool_input": texto},
            {"cwd": cwd, "tool_name": "Edit", "tool_input": {"input": texto}},
        ]

    def ejecutar(self, hook: str, entrada: dict) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(self.raiz / ".hooks" / f"{hook}.py")],
            input=json.dumps(entrada).encode("utf-8"), capture_output=True, cwd=tempfile.gettempdir(),
        )

    def assert_codigo(self, hook: str, texto: str, codigo: int) -> None:
        for entrada in self.entradas(texto):
            with self.subTest(hook=hook, entrada=entrada):
                self.assertEqual(self.ejecutar(hook, entrada).returncode, codigo)

    def test_bloquea_adaptadores_en_cualquier_archivo_del_parche(self):
        for cabecera in (f"*** Update File: {ADAPTADOR}", f"*** Add File: {self.raiz / ADAPTADOR}",
                         f"*** Delete File: {ADAPTADOR}", f"*** Update File: a.md\n*** Move to: {ADAPTADOR}"):
            self.assert_codigo("proteger_adaptadores", parche("*** Update File: AGENTS.md", cabecera), 2)

    def test_bloquea_una_evidencia_existente_y_permite_una_nueva(self):
        self.assert_codigo("proteger_evidencias", parche(f"*** Update File: {EVIDENCIA}"), 2)
        self.assert_codigo("proteger_evidencias", parche(f"*** Add File: {EVIDENCIA}.nueva.md"), 0)

    def test_permite_un_parche_normal_aunque_su_contenido_cite_una_ruta_protegida(self):
        texto = parche("*** Update File: AGENTS.md").replace("+línea", f"+*** Update File: {ADAPTADOR}")
        self.assert_codigo("proteger_adaptadores", texto, 0)

    def test_el_contenido_de_una_escritura_normal_no_se_trata_como_parche(self):
        texto = parche(f"*** Update File: {ADAPTADOR}")
        for campo in ("content", "new_string", "old_string", "file_text"):
            entrada = {"cwd": str(self.raiz), "tool_input": {"file_path": "a.md", campo: texto}}
            with self.subTest(campo):
                self.assertEqual(self.ejecutar("proteger_adaptadores", entrada).returncode, 0)

    def test_bloquea_pese_a_crlf_espacios_o_envoltorio_heredoc(self):
        texto = parche(f"*** Update File: {ADAPTADOR}")
        sangrado = f"*** Begin Patch\n*** Delete File: a.md\n  *** Delete File: {ADAPTADOR}\n*** End Patch\n"
        for variante in (texto.replace("\n", "\r\n"), "\n  " + texto, f"<<'EOF'\n{texto}EOF\n", sangrado):
            self.assert_codigo("proteger_adaptadores", variante, 2)

    def test_una_linea_de_contexto_con_forma_de_cabecera_no_bloquea(self):
        texto = parche("*** Update File: AGENTS.md").replace("+línea", f" *** Update File: {ADAPTADOR}")
        self.assert_codigo("proteger_adaptadores", texto, 0)

    def test_avisa_de_la_sincronia_tras_un_parche_en_una_ruta_vigilada(self):
        (self.raiz / "README.md").write_text("[roto](no-existe.md)\n", encoding="utf-8")
        for entrada in self.entradas(parche("*** Update File: AGENTS.md", "*** Update File: README.md")):
            with self.subTest(entrada=entrada):
                resultado = self.ejecutar("comprobar_sincronia", entrada)
                salida = resultado.stdout if "toolArgs" in entrada else resultado.stderr
                self.assertIn("no-existe.md", salida.decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
