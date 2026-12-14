"""Pruebas del hook de protección de evidencias, sobre una copia temporal de la fábrica."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1]
REQUERIMIENTO = ".specs/proyecto/001-requerimiento"
EVIDENCIA = f"{REQUERIMIENTO}/evidencias/pruebas.md"


def parche(*cabeceras: str) -> str:
    return "*** Begin Patch\n" + "".join(f"{c}\n@@\n+línea\n" for c in cabeceras) + "*** End Patch\n"


class ProtegerEvidenciasTest(unittest.TestCase):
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

    def ejecutar(self, entrada, rol_de_pestana: str | None = None) -> subprocess.CompletedProcess:
        texto = entrada if isinstance(entrada, str) else json.dumps(entrada)
        entorno = {c: v for c, v in os.environ.items() if c != "FACTORY_ROL"}
        if rol_de_pestana:
            entorno["FACTORY_ROL"] = rol_de_pestana
        return subprocess.run(
            [sys.executable, str(self.raiz / ".hooks" / "proteger_evidencias.py")],
            input=texto.encode("utf-8"), capture_output=True, cwd=tempfile.gettempdir(), env=entorno,
        )

    def codigo(self, ruta: str, cwd: Path | None = None) -> int:
        entrada = {"cwd": str(cwd or self.raiz), "tool_name": "Write", "tool_input": {"file_path": ruta}}
        return self.ejecutar(entrada).returncode

    def entrada_evidencia(self, **rol) -> dict:
        return {**rol, "tool_input": {"file_path": str(self.raiz / EVIDENCIA)}}

    def entrada_parche(self, rol: str, texto: str) -> dict:
        return {"agent_type": rol, "tool_name": "apply_patch", "tool_input": texto, "cwd": str(self.raiz)}

    def test_should_allow_documentador_to_edit_existing_evidence_when_role_is_in_input(self):
        self.assertEqual(self.ejecutar(self.entrada_evidencia(agent_type="documentador")).returncode, 0)

    def test_should_allow_documentador_to_edit_existing_evidence_when_role_is_in_agent_type_field(self):
        self.assertEqual(self.ejecutar(self.entrada_evidencia(agentType="documentador")).returncode, 0)

    def test_should_allow_documentador_to_edit_existing_evidence_when_role_is_in_tab(self):
        self.assertEqual(self.ejecutar(self.entrada_evidencia(), "documentador").returncode, 0)

    def test_should_block_documentador_codigo_from_editing_existing_evidence_when_role_is_in_input(self):
        self.assertEqual(self.ejecutar(self.entrada_evidencia(agent_type="documentador-codigo")).returncode, 2)

    def test_should_block_qa_from_editing_existing_evidence_when_role_is_in_tab(self):
        self.assertEqual(self.ejecutar(self.entrada_evidencia(), "qa").returncode, 2)

    def test_should_block_orquestador_from_editing_existing_evidence_when_role_is_in_input(self):
        self.assertEqual(self.ejecutar(self.entrada_evidencia(agent_type="orquestador")).returncode, 2)

    def test_should_explain_the_reason_when_blocking_existing_evidence(self):
        resultado = self.ejecutar(self.entrada_evidencia())
        self.assertIn("evidencia nueva", resultado.stderr.decode("utf-8"))

    def test_should_block_nested_relative_paths_with_both_separators_and_dots_when_path_is_nested(self):
        for ruta in (EVIDENCIA, EVIDENCIA.replace("/", "\\"), f"{REQUERIMIENTO}/evidencias/qa/captura.txt",
                     f"{REQUERIMIENTO}/evidencias/qa/../pruebas.md"):
            with self.subTest(ruta):
                self.assertEqual(self.codigo(ruta), 2)

    def test_should_block_existing_evidence_when_tool_args_is_used_by_copilot(self):
        argumentos = {"path": str(self.raiz / EVIDENCIA)}
        for valor in (argumentos, json.dumps(argumentos)):
            with self.subTest(type(valor).__name__):
                resultado = self.ejecutar({"cwd": str(self.raiz), "toolName": "edit", "toolArgs": valor})
                self.assertEqual(resultado.returncode, 2)

    def test_should_allow_creating_a_new_evidence_when_file_does_not_exist(self):
        for ruta in (f"{REQUERIMIENTO}/evidencias/revision.md", ".specs/proyecto/002-otro/evidencias/pruebas.md"):
            with self.subTest(ruta):
                self.assertEqual(self.codigo(ruta), 0)

    def test_should_allow_other_artifacts_and_evidence_outside_specs_when_path_is_not_protected(self):
        for ruta in (f"{REQUERIMIENTO}/spec.md", f"{REQUERIMIENTO}/plan.md", f"{REQUERIMIENTO}/tasks.md",
                     "docs/evidencias/nota.md"):
            with self.subTest(ruta):
                self.assertEqual(self.codigo(ruta), 0)

    def test_should_allow_specs_outside_the_factory_when_specs_are_elsewhere(self):
        otro = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, otro)
        self.crear(otro / EVIDENCIA)
        self.assertEqual(self.codigo(str(otro / EVIDENCIA), otro), 0)

    def test_should_allow_unreadable_or_pathless_input_when_no_path_is_found(self):
        for entrada in ("", "no es json", "[]", {"tool_input": {}}, {"toolArgs": "x"}):
            with self.subTest(entrada=entrada):
                self.assertEqual(self.ejecutar(entrada).returncode, 0)

    def test_should_allow_documentador_to_update_existing_evidence_when_patch_updates_it(self):
        entrada = self.entrada_parche("documentador", parche(f"*** Update File: {EVIDENCIA}"))
        self.assertEqual(self.ejecutar(entrada).returncode, 0)

    def test_should_block_documentador_from_deleting_existing_evidence_when_patch_deletes_it(self):
        entrada = self.entrada_parche("documentador", parche(f"*** Delete File: {EVIDENCIA}"))
        self.assertEqual(self.ejecutar(entrada).returncode, 2)

    def test_should_block_documentador_from_moving_existing_evidence_when_patch_moves_it(self):
        movida = f"*** Update File: {EVIDENCIA}\n*** Move to: {REQUERIMIENTO}/evidencias/otra.md"
        entrada = self.entrada_parche("documentador", parche(movida))
        self.assertEqual(self.ejecutar(entrada).returncode, 2)

    def test_should_allow_documentador_to_edit_evidence_when_another_file_in_patch_is_moved(self):
        otro = "*** Update File: notas.md\n*** Move to: notas-nuevas.md"
        entrada = self.entrada_parche("documentador", parche(f"*** Update File: {EVIDENCIA}", otro))
        self.assertEqual(self.ejecutar(entrada).returncode, 0)


if __name__ == "__main__":
    unittest.main()
