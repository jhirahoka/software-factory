"""Pruebas de las tablas del README que `verificar_sincronia.py` genera desde `roles.json`."""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / ".agents/skills/mantenimiento-fabrica/scripts"))

import verificar_sincronia  # noqa: E402

CATALOGO = {
    "roles": {
        "orquestador": {"fases": [1, 2, 3], "desactivable": False},
        "analista": {
            "fases": [1, 2],
            "desactivable": True,
            "sin_rol": {"accion": "sesion-principal", "nota": "La hace la sesión principal."},
        },
        "diseno": {
            "fases": [4],
            "condicional": "interfaz",
            "desactivable": True,
            "sin_rol": {"accion": "omitir", "nota": "Se omite."},
        },
        "docs": {
            "fases": [8, 11],
            "desactivable": True,
            "sin_rol": {"accion": "omitir", "nota": "Se omite."},
        },
        "devops": {
            "fases": [10, 11],
            "desactivable": True,
            "sin_rol": {"accion": "sesion-principal", "nota": "La hace la sesión principal."},
        },
    }
}
README = """# Fábrica

## Agentes

<!-- generado:agentes -->
| Agente | Fases | Rol |
|---|---|---|
| `orquestador` | 9 | Coordina. |
| `analista` | 1–2 | Levanta requisitos. |
| `diseno` | 4 | Diseña. |
| `docs` | 8 | Documenta. |
| `devops` | 10 | Despliega. |
<!-- /generado:agentes -->

## Roles desactivados

<!-- generado:roles-desactivados -->
| Rol desactivado | Qué pasa con su fase |
|---|---|
| `nada` | A mano. |
<!-- /generado:roles-desactivados -->

Fin.
"""
AGENTES_ESPERADOS = """| Agente | Fases | Rol |
|---|---|---|
| `orquestador` | 1–3 | Coordina. |
| `analista` | 1–2 | Levanta requisitos. |
| `diseno` | 4 (condicional) | Diseña. |
| `docs` | 8, 11 | Documenta. |
| `devops` | 10–11 | Despliega. |"""
DESACTIVADOS_ESPERADOS = """| Rol desactivado | Qué pasa con su fase |
|---|---|
| `analista`, `devops` | La hace la sesión principal. |
| `diseno`, `docs` | Se omite. |"""


class FormatearFases(unittest.TestCase):
    def test_rangos_consecutivos_con_raya(self):
        self.assertEqual(verificar_sincronia.formatear_fases([1, 2, 3]), "1–3")
        self.assertEqual(verificar_sincronia.formatear_fases([10, 11]), "10–11")

    def test_grupos_separados_por_coma(self):
        self.assertEqual(verificar_sincronia.formatear_fases([8, 11]), "8, 11")
        self.assertEqual(verificar_sincronia.formatear_fases([8, 10, 11]), "8, 10–11")

    def test_una_sola_fase(self):
        self.assertEqual(verificar_sincronia.formatear_fases([4]), "4")

    def test_condicional(self):
        self.assertEqual(verificar_sincronia.formatear_fases([4], condicional=True), "4 (condicional)")


class TablasGeneradas(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        self.escribir_catalogo(CATALOGO)
        self.escribir_readme(README)

    def escribir_catalogo(self, catalogo) -> None:
        texto = catalogo if isinstance(catalogo, str) else json.dumps(catalogo)
        (self.raiz / "roles.json").write_text(texto, encoding="utf-8")

    def escribir_readme(self, texto: str) -> None:
        (self.raiz / "README.md").write_bytes(texto.encode("utf-8"))

    def readme(self) -> str:
        return (self.raiz / "README.md").read_bytes().decode("utf-8")

    def verificar(self, regenerar: bool = False) -> list[str]:
        with contextlib.redirect_stdout(io.StringIO()):
            return verificar_sincronia.verificar_tablas_generadas(self.raiz, regenerar)

    def test_una_tabla_desactualizada_se_avisa_sin_tocar_el_readme(self):
        problemas = self.verificar()
        self.assertEqual(len(problemas), 2)
        self.assertTrue(all("roles.json" in p and "--regenerar" in p for p in problemas))
        self.assertEqual(self.readme(), README)

    def test_regenerar_escribe_las_tablas_y_conserva_las_descripciones(self):
        self.assertEqual(self.verificar(regenerar=True), [])
        texto = self.readme()
        self.assertIn(AGENTES_ESPERADOS, texto)
        self.assertIn(DESACTIVADOS_ESPERADOS, texto)
        self.assertIn("Fin.", texto)
        self.assertEqual(self.verificar(), [])

    def test_regenerar_es_idempotente(self):
        self.verificar(regenerar=True)
        primero = self.readme()
        self.verificar(regenerar=True)
        self.assertEqual(self.readme(), primero)

    def test_cambiar_las_fases_del_catalogo_desincroniza_la_tabla(self):
        self.verificar(regenerar=True)
        catalogo = json.loads(json.dumps(CATALOGO))
        catalogo["roles"]["analista"]["fases"] = [1, 2, 3]
        self.escribir_catalogo(catalogo)
        self.assertEqual(len(self.verificar()), 1)
        self.verificar(regenerar=True)
        self.assertIn("| `analista` | 1–3 | Levanta requisitos. |", self.readme())

    def test_el_orquestador_no_figura_entre_los_desactivados(self):
        self.verificar(regenerar=True)
        desactivados = self.readme().split("<!-- generado:roles-desactivados -->")[1]
        self.assertNotIn("orquestador", desactivados)

    def test_un_rol_del_readme_ausente_del_catalogo_es_un_problema(self):
        catalogo = json.loads(json.dumps(CATALOGO))
        del catalogo["roles"]["docs"]
        self.escribir_catalogo(catalogo)
        problemas = self.verificar(regenerar=True)
        self.assertTrue(any("docs" in p for p in problemas))

    def test_un_rol_del_catalogo_sin_fila_en_el_readme_es_un_problema(self):
        catalogo = json.loads(json.dumps(CATALOGO))
        catalogo["roles"]["nuevo"] = {"fases": [5], "desactivable": False}
        self.escribir_catalogo(catalogo)
        problemas = self.verificar(regenerar=True)
        self.assertTrue(any("nuevo" in p for p in problemas))

    def test_sin_catalogo_no_hace_nada(self):
        (self.raiz / "roles.json").unlink()
        self.assertEqual(self.verificar(regenerar=True), [])
        self.assertEqual(self.readme(), README)

    def test_sin_marcadores_no_hace_nada(self):
        self.escribir_readme("# Fábrica\n\n## Agentes\n")
        self.assertEqual(self.verificar(regenerar=True), [])
        self.assertEqual(self.readme(), "# Fábrica\n\n## Agentes\n")

    def test_una_tabla_sin_alguno_de_sus_marcadores_es_un_problema(self):
        apertura, cierre = "<!-- generado:roles-desactivados -->\n", "<!-- /generado:roles-desactivados -->\n"
        for marcadores in ((apertura,), (cierre,), (apertura, cierre)):
            with self.subTest(marcadores=marcadores):
                texto = README
                for marcador in marcadores:
                    texto = texto.replace(marcador, "")
                self.escribir_readme(texto)
                problemas = self.verificar(regenerar=True)
                self.assertEqual(len(problemas), 1)
                self.assertIn("generado:roles-desactivados", problemas[0])

    def test_un_catalogo_mal_formado_es_un_problema_legible(self):
        for malo in ("{no es json", "[]", {"roles": []}):
            with self.subTest(catalogo=malo):
                self.escribir_catalogo(malo)
                problemas = self.verificar(regenerar=True)
                self.assertEqual(len(problemas), 1)
                self.assertIn("roles.json", problemas[0])
                self.assertEqual(self.readme(), README)


if __name__ == "__main__":
    unittest.main()
