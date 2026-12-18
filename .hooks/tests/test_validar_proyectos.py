"""Pruebas del hook que valida `projects.json` tras editarlo, sobre una copia temporal de la fábrica."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SPEC = ".specs/proyecto/001-requerimiento/spec.md"
README = """# Fábrica

| Fase | Responsabilidades |
| --- | --- |
| 3. Aclaración | Resolver dudas. |
| 12. Fase inventada | Solo existe en la copia. |
"""
ILEGIBLES = ("", "no es json", "[]", {"tool_input": {}}, {"toolArgs": "x"})


def proyecto(**cambios) -> dict:
    return {"name": "demo", "path": "../projects/no-existe", **cambios}


def con_spec(ruta=SPEC, state="Aclaración") -> list[dict]:
    return [proyecto(specs=[{"path": ruta, "state": state}])]


class ValidarProyectosTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        (self.raiz / ".hooks").mkdir()
        for script in (RAIZ / ".hooks").glob("*.py"):
            shutil.copy(script, self.raiz / ".hooks")
        (self.raiz / "README.md").write_text(README, encoding="utf-8")
        (self.raiz / SPEC).parent.mkdir(parents=True)
        (self.raiz / SPEC).write_text("# Spec\n", encoding="utf-8")
        self.projects = self.raiz / "projects.json"

    def guardar(self, contenido) -> None:
        texto = contenido if isinstance(contenido, str) else json.dumps(contenido, ensure_ascii=False)
        self.projects.write_text(texto, encoding="utf-8")

    def ejecutar(self, entrada) -> subprocess.CompletedProcess:
        texto = entrada if isinstance(entrada, str) else json.dumps(entrada)
        return subprocess.run(
            [sys.executable, str(self.raiz / ".hooks" / "validar_proyectos.py")],
            input=texto.encode("utf-8"), capture_output=True, cwd=tempfile.gettempdir(),
        )

    def claude(self, ruta: str | None = None, cwd: Path | None = None) -> dict:
        argumentos = {"file_path": ruta or str(self.projects)}
        return {"cwd": str(cwd or self.raiz), "tool_name": "Edit", "tool_input": argumentos}

    def copilot(self, ruta: str | None = None) -> list[dict]:
        argumentos = {"path": ruta or str(self.projects)}
        return [{"cwd": str(self.raiz), "toolName": "edit", "toolArgs": v} for v in (argumentos, json.dumps(argumentos))]

    def parches(self, ruta: str) -> list[dict]:
        texto = f"*** Begin Patch\n*** Update File: {ruta}\n@@\n+línea\n*** End Patch\n"
        return [
            {"cwd": str(self.raiz), "toolName": "apply_patch", "toolArgs": texto},
            {"cwd": str(self.raiz), "tool_name": "Edit", "tool_input": {"input": texto}},
        ]

    def texto(self, entrada: dict) -> str:
        """Informe que recibe quien edita: el aviso de Copilot o el stderr de Claude Code."""
        resultado = self.ejecutar(entrada)
        if "toolArgs" in entrada:
            return json.loads(resultado.stdout.decode("utf-8"))["additionalContext"]
        return resultado.stderr.decode("utf-8")

    def assert_silencio(self, entrada) -> None:
        resultado = self.ejecutar(entrada)
        self.assertEqual((resultado.returncode, resultado.stdout, resultado.stderr), (0, b"", b""))

    def test_should_stay_silent_when_registry_is_valid(self):
        casos = {
            "lista vacía": [],
            "varios proyectos": [proyecto(), proyecto(name="otro")],
            "nombres duplicados": [proyecto(), proyecto()],
            "opcionales sin validar": [proyecto(description=1, technologies="x")],
            "specs vacío": [proyecto(specs=[])],
            "spec existente": con_spec(),
            "fase leída del README": con_spec(state="Fase inventada"),
        }
        for nombre, contenido in casos.items():
            with self.subTest(nombre):
                self.guardar(contenido)
                self.assert_silencio(self.claude())

    def test_should_stay_silent_when_entries_keep_the_inherited_active_field(self):
        for valores in ((True, True), (True, False), (False, False), ("true", ""), (0, 1), (None, [])):
            with self.subTest(valores=valores):
                primero, segundo = valores
                self.guardar([proyecto(active=primero), proyecto(name="otro", active=segundo)])
                self.assert_silencio(self.claude())

    def test_should_not_mention_active_when_another_rule_is_broken(self):
        roto = proyecto(active="true", specs=[{"path": SPEC, "state": "Terminado"}])
        self.guardar([roto, proyecto(name="otro", active=True), proyecto(name="tercero", active=True)])
        self.assertNotIn("active", self.texto(self.claude()))

    def test_should_not_define_active_when_the_project_template_is_read(self):
        plantilla = json.loads((RAIZ / "templates" / "project.json").read_text(encoding="utf-8-sig"))
        self.assertNotIn("active", plantilla)

    def test_should_stay_silent_when_projects_has_bom(self):
        self.projects.write_text(json.dumps([proyecto()]), encoding="utf-8-sig")
        self.assert_silencio(self.claude())

    def test_should_return_code_2_when_projects_is_not_a_list_of_objects(self):
        for contenido in ("", "[{", "{}", '"texto"', "null", "[1]", "[[]]", "[null]"):
            with self.subTest(contenido=contenido):
                self.guardar(contenido)
                self.assertEqual(self.ejecutar(self.claude()).returncode, 2)

    def test_should_return_code_2_when_projects_file_is_missing(self):
        self.assertEqual(self.ejecutar(self.claude()).returncode, 2)

    def test_should_return_code_2_when_name_or_path_is_not_a_non_empty_string(self):
        for campo in ("name", "path"):
            sin_campo = proyecto()
            del sin_campo[campo]
            for caso in (sin_campo, *(proyecto(**{campo: v}) for v in ("", None, 1, ["x"]))):
                with self.subTest(campo=campo, caso=caso):
                    self.guardar([caso])
                    self.assertEqual(self.ejecutar(self.claude()).returncode, 2)

    def test_should_return_code_2_when_specs_is_not_a_list_of_path_and_state_objects(self):
        casos = (None, "", {}, [SPEC], [None], [{}], [{"path": SPEC}], [{"state": "Aclaración"}],
                 [{"path": 1, "state": "Aclaración"}], [{"path": SPEC, "state": ["Aclaración"]}],
                 [{"path": "", "state": "Aclaración"}], [{"path": SPEC, "state": ""}])
        for specs in casos:
            with self.subTest(specs=specs):
                self.guardar([proyecto(specs=specs)])
                self.assertEqual(self.ejecutar(self.claude()).returncode, 2)

    def test_should_name_the_spec_when_spec_file_does_not_exist(self):
        for ruta in (".specs/proyecto/no-existe.md", ".specs/proyecto"):
            with self.subTest(ruta):
                self.guardar(con_spec(ruta))
                self.assertIn(ruta.rsplit("/", 1)[-1], self.texto(self.claude()))

    def test_should_name_the_spec_when_spec_path_is_absolute(self):
        self.guardar(con_spec(str(self.raiz / SPEC)))
        self.assertIn("spec.md", self.texto(self.claude()))

    def test_should_name_the_state_when_state_is_not_a_phase_title(self):
        for state in ("Terminado", "Mantenimiento", "3. Aclaración", "Fase"):
            with self.subTest(state):
                self.guardar(con_spec(state=state))
                self.assertIn(state, self.texto(self.claude()))

    def test_should_return_code_2_when_phase_table_is_missing_from_readme(self):
        (self.raiz / "README.md").write_text("# Fábrica sin tabla\n", encoding="utf-8")
        self.guardar(con_spec())
        self.assertEqual(self.ejecutar(self.claude()).returncode, 2)

    def test_should_return_code_2_when_readme_is_missing(self):
        (self.raiz / "README.md").unlink()
        self.guardar(con_spec())
        self.assertEqual(self.ejecutar(self.claude()).returncode, 2)

    def test_should_return_code_0_when_copilot_gets_a_warning(self):
        self.guardar(con_spec(state="Terminado"))
        for entrada in self.copilot():
            with self.subTest(type(entrada["toolArgs"]).__name__):
                self.assertEqual(self.ejecutar(entrada).returncode, 0)

    def test_should_include_the_state_when_copilot_gets_a_warning(self):
        self.guardar(con_spec(state="Terminado"))
        for entrada in self.copilot():
            with self.subTest(type(entrada["toolArgs"]).__name__):
                self.assertIn("Terminado", self.texto(entrada))

    def test_should_stay_silent_when_copilot_edits_a_valid_registry(self):
        self.guardar(con_spec())
        for entrada in self.copilot():
            with self.subTest(entrada=entrada):
                self.assert_silencio(entrada)

    def test_should_resolve_relative_path_against_cwd_when_edited_path_is_relative(self):
        self.guardar("[{")
        for entrada in (self.claude("projects.json"), self.claude("../projects.json", self.raiz / ".hooks")):
            with self.subTest(entrada=entrada):
                self.assertEqual(self.ejecutar(entrada).returncode, 2)

    def test_should_warn_after_apply_patch_on_projects_json_when_patch_touches_it(self):
        self.guardar(con_spec(state="Terminado"))
        for entrada in self.parches("projects.json"):
            with self.subTest(entrada=entrada):
                self.assertIn("Terminado", self.texto(entrada))

    def test_should_ignore_other_paths_when_edited(self):
        self.guardar("[{")
        for ruta in ("README.md", "projects.json.bak", "mi-projects.json", "templates/projects.json"):
            for entrada in (self.claude(ruta), *self.copilot(ruta), *self.parches(ruta)):
                with self.subTest(entrada=entrada):
                    self.assert_silencio(entrada)

    def test_should_ignore_projects_json_outside_the_factory_when_edited(self):
        self.guardar("[{")
        otro = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, otro)
        self.assert_silencio(self.claude(str(otro / "projects.json"), otro))

    def test_should_ignore_relative_projects_json_outside_the_factory_when_edited(self):
        self.guardar("[{")
        otro = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, otro)
        self.assert_silencio(self.claude("projects.json", otro))

    def test_should_stay_silent_when_input_is_unreadable_or_has_no_path(self):
        self.guardar("[{")
        for entrada in ILEGIBLES:
            with self.subTest(entrada=entrada):
                self.assert_silencio(entrada)

    def test_should_not_modify_any_file_when_projects_is_checked(self):
        def contenido() -> dict:
            return {p: p.read_bytes() for p in self.raiz.rglob("*") if p.is_file()}

        self.guardar(con_spec(state="Terminado"))
        antes = contenido()
        self.ejecutar(self.claude())
        self.assertEqual(contenido(), antes)


    def test_should_have_the_hook_file_when_factory_is_installed(self):
        self.assertTrue((self.raiz / ".hooks" / "validar_proyectos.py").is_file())

    def test_should_return_code_2_when_spec_file_does_not_exist(self):
        for ruta in (".specs/proyecto/no-existe.md", ".specs/proyecto"):
            with self.subTest(ruta):
                self.guardar(con_spec(ruta))
                self.assertEqual(self.ejecutar(self.claude()).returncode, 2)

    def test_should_return_code_2_when_spec_path_is_absolute(self):
        self.guardar(con_spec(str(self.raiz / SPEC)))
        self.assertEqual(self.ejecutar(self.claude()).returncode, 2)

    def test_should_return_code_2_when_state_is_not_a_phase_title(self):
        for state in ("Terminado", "Mantenimiento", "3. Aclaración", "Fase"):
            with self.subTest(state):
                self.guardar(con_spec(state=state))
                self.assertEqual(self.ejecutar(self.claude()).returncode, 2)

    def test_should_print_nothing_to_stdout_when_warning_in_claude(self):
        self.guardar("[{")
        self.assertEqual(self.ejecutar(self.claude()).stdout, b"")

    def test_should_write_nothing_to_stderr_when_warning_in_copilot(self):
        self.guardar("[{")
        for entrada in self.copilot():
            with self.subTest(type(entrada["toolArgs"]).__name__):
                self.assertEqual(self.ejecutar(entrada).stderr, b"")

    def test_should_return_additional_context_as_only_key_when_warning_in_copilot(self):
        self.guardar("[{")
        for entrada in self.copilot():
            with self.subTest(type(entrada["toolArgs"]).__name__):
                salida = json.loads(self.ejecutar(entrada).stdout.decode("utf-8"))
                self.assertEqual(list(salida), ["additionalContext"])


if __name__ == "__main__":
    unittest.main()
