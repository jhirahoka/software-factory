"""Pruebas del hook que carga el contexto al iniciar sesión, sobre una copia temporal de la fábrica."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
AJUSTES = {"herdr": {"enabled": False}}
ROLES = ("disenador-ui-ux", "orquestador", "qa", "revisor")
CLAUDE = {"session_id": "abc", "hook_event_name": "SessionStart", "source": "startup"}
COPILOT = {"sessionId": "abc", "timestamp": 1, "source": "new"}
DEMO = "- demo (path: ../projects/demo)"
OTRO = "- otro (path: ../projects/otro)"
INVALIDO = "Proyectos registrados: desconocido; projects.json no se puede leer o no es válido."


def proyecto(**cambios) -> dict:
    return {"name": "demo", "path": "../projects/demo", **cambios}


def dos_proyectos(primero=None, segundo=None) -> list[dict]:
    """Proyectos `demo` y `otro`, cada uno con los campos añadidos que se indiquen."""
    return [proyecto(**(primero or {})), proyecto(name="otro", path="../projects/otro", **(segundo or {}))]


PROYECTOS_INVALIDOS = (
    "", "[{", "{}", "null", [1], [{}], [{"name": "demo"}], [{"path": "x"}],
    [{"name": 1, "path": "x"}], [{"name": "demo", "path": None}],
    [{"name": "demo", "path": "x", "specs": "x"}], [{"name": "demo", "path": "x", "specs": [1]}],
    [{"name": "demo", "path": "x", "specs": [{}]}], [{"name": "demo", "path": "x"}, {"name": "otro"}],
)


def casos_invalidos() -> list:
    """Pares (settings, projects) con un único archivo inválido; el otro es válido."""
    ajustes_invalidos = (
        "", "{", "[]", "null", {}, {"herdr": False}, {"herdr": {"enabled": "false"}}, ["qa"],
        {**AJUSTES, "ux-designer": True}, {**AJUSTES, "roles": ["qa"]},
        {**AJUSTES, "roles": {"orquestador": True}}, {**AJUSTES, "roles": {"inventado": False}},
        {**AJUSTES, "roles": {"qa": "false"}},
    )
    return [(a, [proyecto()]) for a in ajustes_invalidos] + [(AJUSTES, p) for p in PROYECTOS_INVALIDOS]


class CargarContextoTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        (self.raiz / ".hooks").mkdir()
        for script in (RAIZ / ".hooks").glob("*.py"):
            shutil.copy(script, self.raiz / ".hooks")
        shutil.copy(RAIZ / "roles.json", self.raiz)
        (self.raiz / ".agents").mkdir()
        for rol in ROLES:
            (self.raiz / ".agents" / f"{rol}.agent.md").write_text("x", encoding="utf-8")
        self.settings = self.raiz / "settings.json"
        self.projects = self.raiz / "projects.json"
        self.guardar(self.settings, AJUSTES)
        self.guardar(self.projects, [proyecto()])

    def guardar(self, archivo: Path, contenido) -> None:
        texto = contenido if isinstance(contenido, str) else json.dumps(contenido, ensure_ascii=False)
        archivo.write_text(texto, encoding="utf-8")

    def ejecutar(self, entrada=CLAUDE) -> subprocess.CompletedProcess:
        hook = self.raiz / ".hooks" / "cargar_contexto.py"
        if isinstance(entrada, dict):
            entrada = json.dumps({"cwd": str(self.raiz), **entrada})
        if isinstance(entrada, str):
            entrada = entrada.encode("utf-8")
        return subprocess.run(
            [sys.executable, str(hook)], input=entrada, capture_output=True, cwd=tempfile.gettempdir()
        )

    def contexto(self, entrada=CLAUDE) -> str:
        """Texto que recibe el usuario: el campo `additionalContext` si la entrada es de Copilot."""
        resultado = self.ejecutar(entrada)
        texto = resultado.stdout.decode("utf-8")
        if b'"sessionId"' in (entrada if isinstance(entrada, bytes) else json.dumps(entrada).encode("utf-8")):
            return json.loads(texto)["additionalContext"]
        return texto

    def lineas_de_roles(self, entrada=CLAUDE) -> list[str]:
        return [linea for linea in self.contexto(entrada).splitlines() if linea.startswith("Roles desactivados:")]

    def bloque_de_proyectos(self, entrada=CLAUDE) -> list[str]:
        """Líneas desde `Proyectos registrados` hasta el final; vacío si no aparece."""
        return "".join(self.contexto(entrada).partition("Proyectos registrados")[1:]).splitlines()

    def test_should_have_the_hook_file_when_factory_is_installed(self):
        self.assertTrue((self.raiz / ".hooks" / "cargar_contexto.py").is_file())

    def test_should_exit_with_zero_when_context_is_loaded(self):
        self.assertEqual(self.ejecutar().returncode, 0)

    def test_should_write_nothing_to_stderr_when_context_is_loaded(self):
        self.assertEqual(self.ejecutar().stderr, b"")

    def test_should_print_non_empty_text_when_context_is_loaded(self):
        self.assertTrue(self.contexto().strip())

    def test_should_not_print_a_traceback_when_context_is_loaded(self):
        self.assertNotIn("Traceback", self.contexto())

    def test_should_print_plain_text_when_entry_is_claude(self):
        self.assertNotIn("additionalContext", self.ejecutar().stdout.decode("utf-8"))

    def test_should_report_herdr_enabled_in_lowercase_when_herdr_is_false(self):
        self.guardar(self.settings, {"herdr": {"enabled": False}})
        self.assertIn("herdr.enabled=false", self.contexto())

    def test_should_report_herdr_enabled_in_lowercase_when_herdr_is_true(self):
        self.guardar(self.settings, {"herdr": {"enabled": True}})
        self.assertIn("herdr.enabled=true", self.contexto())

    def test_should_not_mention_ux_designer_when_herdr_is_configured(self):
        self.assertNotIn("ux-designer", self.contexto())

    def test_should_report_no_disabled_roles_when_none_is_false(self):
        for ajustes in (AJUSTES, {**AJUSTES, "roles": {}}, {**AJUSTES, "roles": {"qa": True}}):
            with self.subTest(ajustes=ajustes):
                self.guardar(self.settings, ajustes)
                self.assertEqual(self.lineas_de_roles(), ["Roles desactivados: ninguno"])

    def test_should_list_only_false_roles_in_alphabetical_order_when_roles_are_disabled(self):
        roles = {"revisor": False, "qa": True, "disenador-ui-ux": False}
        self.guardar(self.settings, {**AJUSTES, "roles": roles})
        for entrada in (CLAUDE, COPILOT):
            with self.subTest(entrada=entrada):
                self.assertEqual(self.lineas_de_roles(entrada), ["Roles desactivados: disenador-ui-ux, revisor"])

    def test_should_report_none_design_library_when_block_is_absent(self):
        self.assertIn("Librería de diseño: none", self.contexto())

    def test_should_report_the_chosen_design_library(self):
        self.guardar(self.settings, {**AJUSTES, "design": {"library": "impeccable"}})
        self.assertIn("Librería de diseño: impeccable", self.contexto())

    def test_should_name_the_invalid_design_library_when_value_is_unknown(self):
        self.guardar(self.settings, {**AJUSTES, "design": {"library": "foo"}})
        self.assertIn("Librería de diseño: desconocida", self.contexto())

    def test_should_report_one_roles_line_when_roles_are_read(self):
        self.assertEqual(len(self.lineas_de_roles()), 1)

    def test_should_name_the_invalid_setting_as_unknown_when_roles_config_is_invalid(self):
        casos = (
            ("{", "settings.json"),
            ("[]", "settings.json"),
            ({**AJUSTES, "ux-designer": True}, "roles.disenador-ui-ux"),
            ({**AJUSTES, "ux-designer": False, "roles": {"orquestador": False}}, "roles.disenador-ui-ux"),
            ({**AJUSTES, "roles": ["qa"]}, "roles"),
            ({**AJUSTES, "roles": {"orquestador": True}}, "orquestador"),
            ({**AJUSTES, "roles": {"inventado": False}}, "inventado"),
            ({**AJUSTES, "roles": {"qa": "false"}}, "qa"),
        )
        for ajustes, _ in casos:
            for entrada in (CLAUDE, COPILOT):
                with self.subTest(ajustes=ajustes, entrada=entrada):
                    self.guardar(self.settings, ajustes)
                    self.assertIn("desconocido", self.lineas_de_roles(entrada)[0])

    def test_should_name_the_offending_setting_when_roles_config_is_invalid(self):
        casos = (
            ("{", "settings.json"),
            ("[]", "settings.json"),
            ({**AJUSTES, "ux-designer": True}, "roles.disenador-ui-ux"),
            ({**AJUSTES, "ux-designer": False, "roles": {"orquestador": False}}, "roles.disenador-ui-ux"),
            ({**AJUSTES, "roles": ["qa"]}, "roles"),
            ({**AJUSTES, "roles": {"orquestador": True}}, "orquestador"),
            ({**AJUSTES, "roles": {"inventado": False}}, "inventado"),
            ({**AJUSTES, "roles": {"qa": "false"}}, "qa"),
        )
        for ajustes, fragmento in casos:
            for entrada in (CLAUDE, COPILOT):
                with self.subTest(ajustes=ajustes, entrada=entrada):
                    self.guardar(self.settings, ajustes)
                    self.assertIn(fragmento, self.lineas_de_roles(entrada)[0])

    def test_should_list_every_project_with_path_specs_and_state_when_several_are_registered(self):
        specs = [{"path": ".specs/demo/001-alta/spec.md", "state": "Aclaración"},
                 {"path": ".specs/demo/002-baja/spec.md", "state": "Revisión"}]
        self.guardar(self.projects, dos_proyectos({"specs": specs}))
        self.assertEqual(self.bloque_de_proyectos(), [
            "Proyectos registrados:",
            DEMO,
            "  - spec .specs/demo/001-alta/spec.md: Aclaración",
            "  - spec .specs/demo/002-baja/spec.md: Revisión",
            OTRO,
        ])

    def test_should_list_the_project_without_spec_lines_when_it_has_no_specs(self):
        for caso in (proyecto(), proyecto(specs=[])):
            with self.subTest(caso=caso):
                self.guardar(self.projects, [caso])
                self.assertEqual(self.bloque_de_proyectos(), ["Proyectos registrados:", DEMO])

    def test_should_report_none_when_registry_is_empty(self):
        self.guardar(self.projects, [])
        self.assertEqual(self.bloque_de_proyectos(), ["Proyectos registrados: ninguno"])

    def test_should_ignore_the_inherited_active_field_when_entries_keep_it(self):
        for valores in ((True, True), (True, False), (False, False), ("true", None), (1, [])):
            with self.subTest(valores=valores):
                primero, segundo = ({"active": v} for v in valores)
                self.guardar(self.projects, dos_proyectos(primero, segundo))
                self.assertEqual(self.bloque_de_proyectos(), ["Proyectos registrados:", DEMO, OTRO])

    def test_should_not_mention_an_active_project_when_context_is_loaded(self):
        heredado = dos_proyectos({"active": True}, {"active": True})
        for contenido in ([], [proyecto()], heredado, "[{"):
            with self.subTest(contenido=contenido):
                self.guardar(self.projects, contenido)
                self.assertNotIn("Proyecto activo", self.contexto())

    def test_should_return_additional_context_key_when_entry_is_copilot(self):
        salida = json.loads(self.ejecutar(COPILOT).stdout.decode("utf-8"))
        self.assertEqual(list(salida), ["additionalContext"])

    def test_should_include_herdr_state_when_entry_is_copilot(self):
        self.assertIn("herdr.enabled=false", self.contexto(COPILOT))

    def test_should_include_disabled_roles_line_when_entry_is_copilot(self):
        self.assertIn("Roles desactivados: ninguno", self.contexto(COPILOT))

    def test_should_include_registered_projects_when_entry_is_copilot(self):
        self.guardar(self.projects, dos_proyectos())
        self.assertEqual(self.bloque_de_proyectos(COPILOT), ["Proyectos registrados:", DEMO, OTRO])

    def test_should_print_plain_text_when_input_is_unreadable(self):
        for entrada in (b"", b"no es json", b"[]", b"null", b"\xff\xfe\x00"):
            with self.subTest(entrada=entrada):
                self.assertIn("herdr.enabled=false", self.contexto(entrada))

    def test_should_report_the_project_when_input_is_unreadable(self):
        for entrada in (b"", b"no es json", b"[]", b"null", b"\xff\xfe\x00"):
            with self.subTest(entrada=entrada):
                self.assertIn("demo", self.contexto(entrada))

    def test_should_read_files_with_bom_when_files_have_bom(self):
        for archivo in (self.settings, self.projects):
            archivo.write_text(archivo.read_text(encoding="utf-8"), encoding="utf-8-sig")
        self.assertIn("herdr.enabled=false", self.contexto())

    def test_should_read_copilot_entry_with_bom_when_entry_has_bom(self):
        bom = json.dumps(COPILOT).encode("utf-8-sig")
        self.assertIn("demo", self.contexto(bom))

    def test_should_name_the_missing_file_when_a_file_is_absent(self):
        for archivo in (self.settings, self.projects):
            with self.subTest(archivo.name):
                contenido = archivo.read_bytes()
                archivo.unlink()
                try:
                    for entrada in (CLAUDE, COPILOT):
                        with self.subTest(entrada=entrada):
                            self.assertIn(archivo.name, self.contexto(entrada))
                finally:
                    archivo.write_bytes(contenido)

    def test_should_report_unreadable_settings_when_settings_are_invalid(self):
        for contenido in ("", "{", "[]", "null", {}, {"herdr": False}, {"herdr": {"enabled": "false"}}):
            with self.subTest(contenido=contenido):
                self.guardar(self.settings, contenido)
                self.assertIn("settings.json: no se puede leer", self.contexto())

    def test_should_report_an_unknown_registry_when_projects_are_invalid(self):
        for contenido in PROYECTOS_INVALIDOS:
            with self.subTest(contenido=contenido):
                self.guardar(self.projects, contenido)
                self.assertEqual(self.bloque_de_proyectos(), [INVALIDO])

    def test_should_not_modify_any_file_when_context_is_loaded(self):
        def contenido() -> dict:
            return {p: p.read_bytes() for p in self.raiz.rglob("*")
                    if p.is_file() and "__pycache__" not in p.parts}

        antes = contenido()
        self.ejecutar()
        self.assertEqual(contenido(), antes)


    def test_should_read_projects_with_bom_when_projects_has_bom(self):
        self.projects.write_text(json.dumps([proyecto()]), encoding="utf-8-sig")
        self.assertIn("demo", self.contexto())

    def test_should_exit_zero_when_settings_or_projects_are_invalid(self):
        for ajustes, proyectos in casos_invalidos():
            with self.subTest(ajustes=ajustes, proyectos=proyectos):
                self.guardar(self.settings, ajustes)
                self.guardar(self.projects, proyectos)
                self.assertEqual(self.ejecutar().returncode, 0)

    def test_should_write_nothing_to_stderr_when_settings_or_projects_are_invalid(self):
        for ajustes, proyectos in casos_invalidos():
            with self.subTest(ajustes=ajustes, proyectos=proyectos):
                self.guardar(self.settings, ajustes)
                self.guardar(self.projects, proyectos)
                self.assertEqual(self.ejecutar().stderr, b"")

    def test_should_print_non_empty_text_when_settings_or_projects_are_invalid(self):
        for ajustes, proyectos in casos_invalidos():
            with self.subTest(ajustes=ajustes, proyectos=proyectos):
                self.guardar(self.settings, ajustes)
                self.guardar(self.projects, proyectos)
                self.assertTrue(self.contexto().strip())

    def test_should_not_print_traceback_when_settings_or_projects_are_invalid(self):
        for ajustes, proyectos in casos_invalidos():
            with self.subTest(ajustes=ajustes, proyectos=proyectos):
                self.guardar(self.settings, ajustes)
                self.guardar(self.projects, proyectos)
                self.assertNotIn("Traceback", self.contexto())

    def test_should_exit_zero_when_a_file_is_absent(self):
        for archivo in (self.settings, self.projects):
            with self.subTest(archivo.name):
                contenido = archivo.read_bytes()
                archivo.unlink()
                try:
                    self.assertEqual(self.ejecutar().returncode, 0)
                finally:
                    archivo.write_bytes(contenido)

    def test_should_write_nothing_to_stderr_when_a_file_is_absent(self):
        for archivo in (self.settings, self.projects):
            with self.subTest(archivo.name):
                contenido = archivo.read_bytes()
                archivo.unlink()
                try:
                    self.assertEqual(self.ejecutar().stderr, b"")
                finally:
                    archivo.write_bytes(contenido)

    def test_should_exit_zero_when_input_is_unreadable(self):
        for entrada in (b"", b"no es json", b"[]", b"null", b"\xff\xfe\x00"):
            with self.subTest(entrada=entrada):
                self.assertEqual(self.ejecutar(entrada).returncode, 0)

    def test_should_write_nothing_to_stderr_when_input_is_unreadable(self):
        for entrada in (b"", b"no es json", b"[]", b"null", b"\xff\xfe\x00"):
            with self.subTest(entrada=entrada):
                self.assertEqual(self.ejecutar(entrada).stderr, b"")

    def test_should_not_print_traceback_when_input_is_unreadable(self):
        for entrada in (b"", b"no es json", b"[]", b"null", b"\xff\xfe\x00"):
            with self.subTest(entrada=entrada):
                self.assertNotIn("Traceback", self.contexto(entrada))


if __name__ == "__main__":
    unittest.main()
