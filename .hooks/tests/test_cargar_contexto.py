"""Pruebas del hook que carga el contexto al iniciar sesión, sobre una copia temporal de la fábrica."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
AJUSTES = {"herdr": {"enabled": False}, "ux-designer": True}
CLAUDE = {"session_id": "abc", "hook_event_name": "SessionStart", "source": "startup"}
COPILOT = {"sessionId": "abc", "timestamp": 1, "source": "new"}


def proyecto(**cambios) -> dict:
    return {"name": "demo", "path": "../projects/demo", "active": True, **cambios}


class CargarContextoTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        (self.raiz / ".hooks").mkdir()
        for script in (RAIZ / ".hooks").glob("*.py"):
            shutil.copy(script, self.raiz / ".hooks")
        self.settings = self.raiz / "settings.json"
        self.projects = self.raiz / "projects.json"
        self.guardar(self.settings, AJUSTES)
        self.guardar(self.projects, [proyecto()])

    def guardar(self, archivo: Path, contenido) -> None:
        texto = contenido if isinstance(contenido, str) else json.dumps(contenido, ensure_ascii=False)
        archivo.write_text(texto, encoding="utf-8")

    def contexto(self, entrada=CLAUDE) -> str:
        """Ejecuta el hook, comprueba el formato de cada plataforma y devuelve el texto."""
        hook = self.raiz / ".hooks" / "cargar_contexto.py"
        self.assertTrue(hook.is_file(), "falta el hook .hooks/cargar_contexto.py")
        if isinstance(entrada, dict):
            entrada = json.dumps({"cwd": str(self.raiz), **entrada})
        if isinstance(entrada, str):
            entrada = entrada.encode("utf-8")
        resultado = subprocess.run(
            [sys.executable, str(hook)], input=entrada, capture_output=True, cwd=tempfile.gettempdir()
        )
        self.assertEqual((resultado.returncode, resultado.stderr), (0, b""))
        texto = resultado.stdout.decode("utf-8")
        if b'"sessionId"' in entrada:
            salida = json.loads(texto)
            self.assertEqual(list(salida), ["additionalContext"])
            texto = salida["additionalContext"]
        else:
            try:
                self.assertNotIsInstance(json.loads(texto), dict)
            except ValueError:
                pass
        self.assertTrue(texto.strip())
        self.assertNotIn("Traceback", texto)
        return texto

    def assert_contiene(self, texto: str, *fragmentos: str) -> None:
        for fragmento in fragmentos:
            self.assertIn(fragmento, texto)

    def test_informa_los_ajustes_en_minusculas(self):
        for herdr, ux, esperado in ((False, True, ("herdr.enabled=false", "ux-designer=true")),
                                    (True, False, ("herdr.enabled=true", "ux-designer=false"))):
            with self.subTest(esperado):
                self.guardar(self.settings, {"herdr": {"enabled": herdr}, "ux-designer": ux})
                self.assert_contiene(self.contexto(), *esperado)

    def test_informa_el_proyecto_activo_con_sus_specs(self):
        specs = [{"path": ".specs/demo/001-alta/spec.md", "state": "Aclaración"},
                 {"path": ".specs/demo/002-baja/spec.md", "state": "Revisión"}]
        inactivo = proyecto(name="aparcado", path="../projects/aparcado", active=False)
        self.guardar(self.projects, [inactivo, proyecto(specs=specs)])
        texto = self.contexto()
        self.assert_contiene(texto, "demo", "../projects/demo", *(v for s in specs for v in s.values()))
        self.assertNotIn("aparcado", texto)

    def test_admite_un_proyecto_activo_sin_specs(self):
        for caso in (proyecto(), proyecto(specs=[])):
            with self.subTest(caso=caso):
                self.guardar(self.projects, [caso])
                self.assert_contiene(self.contexto(), "demo", "../projects/demo")

    def test_indica_ninguno_sin_proyecto_activo(self):
        for contenido in ([], [proyecto(active=False)]):
            with self.subTest(contenido=contenido):
                self.guardar(self.projects, contenido)
                self.assertIn("ninguno", self.contexto())

    def test_entrega_a_copilot_un_unico_objeto_json(self):
        self.assert_contiene(self.contexto(COPILOT), "herdr.enabled=false", "ux-designer=true", "demo")

    def test_entrega_texto_plano_si_la_entrada_es_ilegible(self):
        for entrada in (b"", b"no es json", b"[]", b"null", b"\xff\xfe\x00"):
            with self.subTest(entrada=entrada):
                self.assert_contiene(self.contexto(entrada), "herdr.enabled=false", "demo")

    def test_acepta_bom(self):
        for archivo in (self.settings, self.projects):
            archivo.write_text(archivo.read_text(encoding="utf-8"), encoding="utf-8-sig")
        self.assert_contiene(self.contexto(), "herdr.enabled=false", "demo")
        bom = json.dumps(COPILOT).encode("utf-8-sig")
        self.assertIn("demo", self.contexto(bom))

    def test_indica_los_archivos_ausentes(self):
        for archivo in (self.settings, self.projects):
            with self.subTest(archivo.name):
                contenido = archivo.read_bytes()
                archivo.unlink()
                for entrada in (CLAUDE, COPILOT):
                    self.assertIn(archivo.name, self.contexto(entrada))
                archivo.write_bytes(contenido)

    def test_indica_settings_invalido_o_inesperado(self):
        for contenido in ("", "{", "[]", "null", {}, {"herdr": {"enabled": False}},
                          {**AJUSTES, "herdr": False}, {**AJUSTES, "herdr": {"enabled": "false"}}):
            with self.subTest(contenido=contenido):
                self.guardar(self.settings, contenido)
                self.assertIn("settings.json", self.contexto())

    def test_indica_projects_invalido_o_inesperado(self):
        casos = ("", "[{", "{}", "null", [1], [proyecto(active="true")], [{"active": True}],
                 [proyecto(name=1)], [proyecto(specs="x")], [proyecto(specs=[1])], [proyecto(specs=[{}])])
        for contenido in casos:
            with self.subTest(contenido=contenido):
                self.guardar(self.projects, contenido)
                self.assertIn("projects.json", self.contexto())

    def test_indica_que_hay_mas_de_un_proyecto_activo(self):
        self.guardar(self.projects, [proyecto(), proyecto(name="otro")])
        self.assertIn("active", self.contexto())

    def test_no_modifica_nada(self):
        def contenido() -> dict:
            return {p: p.read_bytes() for p in self.raiz.rglob("*")
                    if p.is_file() and "__pycache__" not in p.parts}

        antes = contenido()
        self.contexto()
        self.assertEqual(contenido(), antes)


if __name__ == "__main__":
    unittest.main()
