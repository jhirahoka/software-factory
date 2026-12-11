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
    return {"name": "demo", "path": "../projects/no-existe", "active": False, **cambios}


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
        hook = self.raiz / ".hooks" / "validar_proyectos.py"
        # Sin esto, Python devuelve 2 al no encontrar el script y parecería un aviso.
        self.assertTrue(hook.is_file(), "falta el hook .hooks/validar_proyectos.py")
        texto = entrada if isinstance(entrada, str) else json.dumps(entrada)
        return subprocess.run(
            [sys.executable, str(hook)],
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

    def assert_silencio(self, entrada) -> None:
        resultado = self.ejecutar(entrada)
        self.assertEqual((resultado.returncode, resultado.stdout, resultado.stderr), (0, b"", b""))

    def informe(self, entrada: dict) -> str:
        """Comprueba el formato del aviso de cada plataforma y devuelve el informe."""
        resultado = self.ejecutar(entrada)
        if "toolArgs" in entrada:
            self.assertEqual((resultado.returncode, resultado.stderr), (0, b""))
            salida = json.loads(resultado.stdout.decode("utf-8"))
            self.assertEqual(list(salida), ["additionalContext"])
            texto = salida["additionalContext"]
        else:
            self.assertEqual((resultado.returncode, resultado.stdout), (2, b""))
            texto = resultado.stderr.decode("utf-8")
        self.assertTrue(texto.strip())
        self.assertNotIn("Traceback", texto)
        return texto

    def assert_avisa(self, contenido, menciona: str = "") -> None:
        self.guardar(contenido)
        self.assertIn(menciona, self.informe(self.claude()))

    def assert_valido(self, contenido) -> None:
        self.guardar(contenido)
        self.assert_silencio(self.claude())

    def test_calla_con_un_registro_valido(self):
        casos = {
            "lista vacía": [],
            "ninguno activo": [proyecto(), proyecto(name="otro")],
            "uno activo": [proyecto(active=True), proyecto()],
            "nombres duplicados": [proyecto(), proyecto()],
            "opcionales sin validar": [proyecto(description=1, technologies="x", **{"design-system": None})],
            "specs vacío": [proyecto(specs=[])],
            "spec existente": con_spec(),
            "fase leída del README": con_spec(state="Fase inventada"),
        }
        for nombre, contenido in casos.items():
            with self.subTest(nombre):
                self.assert_valido(contenido)

    def test_acepta_bom(self):
        self.projects.write_text(json.dumps([proyecto()]), encoding="utf-8-sig")
        self.assert_silencio(self.claude())

    def test_avisa_si_no_es_json_valido_o_no_es_una_lista_de_objetos(self):
        for contenido in ("", "[{", "{}", '"texto"', "null", "[1]", "[[]]", '[null]'):
            with self.subTest(contenido=contenido):
                self.assert_avisa(contenido)

    def test_avisa_si_el_archivo_no_existe(self):
        self.informe(self.claude())

    def test_avisa_si_name_o_path_no_son_cadenas_no_vacias(self):
        for campo in ("name", "path"):
            sin_campo = proyecto()
            del sin_campo[campo]
            for caso in (sin_campo, *(proyecto(**{campo: v}) for v in ("", None, 1, ["x"]))):
                with self.subTest(campo=campo, caso=caso):
                    self.assert_avisa([caso])

    def test_avisa_si_active_no_es_booleano(self):
        sin_active = proyecto()
        del sin_active["active"]
        for caso in (sin_active, *(proyecto(active=v) for v in ("true", "", 0, 1, None))):
            with self.subTest(caso=caso):
                self.assert_avisa([caso])

    def test_avisa_si_hay_mas_de_un_proyecto_activo(self):
        self.assert_avisa([proyecto(active=True), proyecto(name="otro", active=True)])

    def test_avisa_si_specs_no_es_una_lista_de_objetos_con_path_y_state(self):
        casos = (None, "", {}, [SPEC], [None], [{}], [{"path": SPEC}], [{"state": "Aclaración"}],
                 [{"path": 1, "state": "Aclaración"}], [{"path": SPEC, "state": ["Aclaración"]}],
                 [{"path": "", "state": "Aclaración"}], [{"path": SPEC, "state": ""}])
        for specs in casos:
            with self.subTest(specs=specs):
                self.assert_avisa([proyecto(specs=specs)])

    def test_avisa_si_la_spec_no_es_un_archivo_existente(self):
        for ruta in (".specs/proyecto/no-existe.md", ".specs/proyecto"):
            with self.subTest(ruta):
                self.assert_avisa(con_spec(ruta), ruta.rsplit("/", 1)[-1])

    def test_avisa_si_la_ruta_de_la_spec_es_absoluta(self):
        self.assert_avisa(con_spec(str(self.raiz / SPEC)), "spec.md")

    def test_avisa_si_state_no_es_un_titulo_de_fase(self):
        # "Mantenimiento" está en el README real, pero no en el de la copia.
        for state in ("Terminado", "Mantenimiento", "3. Aclaración", "Fase"):
            with self.subTest(state):
                self.assert_avisa(con_spec(state=state), state)

    def test_avisa_si_no_puede_leer_la_tabla_de_fases(self):
        readme = self.raiz / "README.md"
        readme.write_text("# Fábrica sin tabla\n", encoding="utf-8")
        with self.subTest("sin tabla"):
            self.assert_avisa(con_spec())
        readme.unlink()
        with self.subTest("sin README"):
            self.assert_avisa(con_spec())

    def test_avisa_a_copilot_con_un_unico_objeto_json(self):
        self.guardar(con_spec(state="Terminado"))
        for entrada in self.copilot():
            with self.subTest(type(entrada["toolArgs"]).__name__):
                self.assertIn("Terminado", self.informe(entrada))

    def test_calla_a_copilot_sin_problemas(self):
        self.guardar(con_spec())
        for entrada in self.copilot():
            with self.subTest(entrada=entrada):
                self.assert_silencio(entrada)

    def test_resuelve_la_ruta_relativa_contra_cwd(self):
        self.guardar("[{")
        self.informe(self.claude("projects.json"))
        self.informe(self.claude("../projects.json", self.raiz / ".hooks"))

    def test_avisa_tras_un_apply_patch_sobre_projects_json(self):
        self.guardar(con_spec(state="Terminado"))
        for entrada in self.parches("projects.json"):
            with self.subTest(entrada=entrada):
                self.assertIn("Terminado", self.informe(entrada))

    def test_ignora_otras_rutas(self):
        self.guardar("[{")
        for ruta in ("README.md", "projects.json.bak", "mi-projects.json", "templates/projects.json"):
            for entrada in (self.claude(ruta), *self.copilot(ruta), *self.parches(ruta)):
                with self.subTest(entrada=entrada):
                    self.assert_silencio(entrada)

    def test_ignora_un_projects_json_de_fuera_de_la_fabrica(self):
        self.guardar("[{")
        otro = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, otro)
        self.assert_silencio(self.claude(str(otro / "projects.json"), otro))
        self.assert_silencio(self.claude("projects.json", otro))

    def test_ignora_las_entradas_ilegibles_o_sin_ruta(self):
        self.guardar("[{")
        for entrada in ILEGIBLES:
            with self.subTest(entrada=entrada):
                self.assert_silencio(entrada)

    def test_no_modifica_nada(self):
        def contenido() -> dict:
            return {p: p.read_bytes() for p in self.raiz.rglob("*") if p.is_file()}

        self.guardar(con_spec(state="Terminado"))
        antes = contenido()
        self.informe(self.claude())
        self.assertEqual(contenido(), antes)


if __name__ == "__main__":
    unittest.main()
