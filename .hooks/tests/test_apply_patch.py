"""Los hooks leen las rutas del texto de `apply_patch`, sobre una copia temporal de la fábrica."""

import json
import os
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
        entorno = {c: v for c, v in os.environ.items() if c != "FACTORY_ROL"}
        return subprocess.run(
            [sys.executable, str(self.raiz / ".hooks" / f"{hook}.py")],
            input=json.dumps(entrada).encode("utf-8"), capture_output=True, cwd=tempfile.gettempdir(), env=entorno,
        )

    def codigos(self, hook: str, texto: str) -> list[int]:
        return [self.ejecutar(hook, entrada).returncode for entrada in self.entradas(texto)]

    def test_should_block_adapter_edits_when_any_patch_header_targets_an_adapter(self):
        cabeceras = (f"*** Update File: {ADAPTADOR}", f"*** Add File: {self.raiz / ADAPTADOR}",
                     f"*** Delete File: {ADAPTADOR}", f"*** Update File: a.md\n*** Move to: {ADAPTADOR}")
        for cabecera in cabeceras:
            with self.subTest(cabecera):
                codigos = self.codigos("proteger_adaptadores", parche("*** Update File: AGENTS.md", cabecera))
                self.assertEqual(set(codigos), {2})

    def test_should_block_existing_evidence_when_patch_updates_it(self):
        codigos = self.codigos("proteger_evidencias", parche(f"*** Update File: {EVIDENCIA}"))
        self.assertEqual(set(codigos), {2})

    def test_should_allow_new_evidence_when_patch_adds_it(self):
        codigos = self.codigos("proteger_evidencias", parche(f"*** Add File: {EVIDENCIA}.nueva.md"))
        self.assertEqual(set(codigos), {0})

    def test_should_allow_normal_patch_when_its_content_cites_a_protected_path(self):
        texto = parche("*** Update File: AGENTS.md").replace("+línea", f"+*** Update File: {ADAPTADOR}")
        codigos = self.codigos("proteger_adaptadores", texto)
        self.assertEqual(set(codigos), {0})

    def test_should_ignore_content_of_normal_write_when_it_looks_like_a_patch(self):
        texto = parche(f"*** Update File: {ADAPTADOR}")
        for campo in ("content", "new_string", "old_string", "file_text"):
            entrada = {"cwd": str(self.raiz), "tool_input": {"file_path": "a.md", campo: texto}}
            with self.subTest(campo):
                self.assertEqual(self.ejecutar("proteger_adaptadores", entrada).returncode, 0)

    def test_should_block_adapter_edits_when_patch_has_crlf_spaces_or_heredoc_wrapper(self):
        texto = parche(f"*** Update File: {ADAPTADOR}")
        sangrado = f"*** Begin Patch\n*** Delete File: a.md\n  *** Delete File: {ADAPTADOR}\n*** End Patch\n"
        variantes = (texto.replace("\n", "\r\n"), "\n  " + texto, f"<<'EOF'\n{texto}EOF\n", sangrado)
        for variante in variantes:
            with self.subTest(variante):
                self.assertEqual(set(self.codigos("proteger_adaptadores", variante)), {2})

    def test_should_allow_adapter_path_when_it_is_only_a_context_line(self):
        texto = parche("*** Update File: AGENTS.md").replace("+línea", f" *** Update File: {ADAPTADOR}")
        codigos = self.codigos("proteger_adaptadores", texto)
        self.assertEqual(set(codigos), {0})

    def test_should_warn_about_sync_when_patch_touches_a_watched_path(self):
        (self.raiz / "README.md").write_text("[roto](no-existe.md)\n", encoding="utf-8")
        for entrada in self.entradas(parche("*** Update File: AGENTS.md", "*** Update File: README.md")):
            with self.subTest(entrada=entrada):
                resultado = self.ejecutar("comprobar_sincronia", entrada)
                salida = resultado.stdout if "toolArgs" in entrada else resultado.stderr
                self.assertIn(b"no-existe.md", salida)


if __name__ == "__main__":
    unittest.main()
