"""Pruebas de `catalogo_roles` y de `roles_desactivados` frente al catálogo `roles.json`."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.dont_write_bytecode = True

from comun import catalogo_roles, roles_desactivados  # noqa: E402

CATALOGO = {
    "roles": {
        "orquestador": {"fases": [1], "desactivable": False},
        "qa": {"fases": [9], "desactivable": True},
        "revisor": {"fases": [9], "desactivable": False},
    },
}


class RaizTemporal(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)

    def escribir(self, nombre: str, texto: str, codificacion: str = "utf-8") -> None:
        (self.raiz / nombre).write_text(texto, encoding=codificacion)


class CatalogoRolesTest(RaizTemporal):
    def test_should_return_the_catalog_when_roles_json_is_valid(self):
        self.escribir("roles.json", json.dumps(CATALOGO))
        self.assertEqual(catalogo_roles(self.raiz), CATALOGO)

    def test_should_return_the_catalog_when_roles_json_has_a_bom(self):
        self.escribir("roles.json", json.dumps(CATALOGO), "utf-8-sig")
        self.assertEqual(catalogo_roles(self.raiz), CATALOGO)

    def test_should_return_empty_dict_when_roles_json_is_missing(self):
        self.assertEqual(catalogo_roles(self.raiz), {})

    def test_should_return_empty_dict_when_roles_json_is_unreadable_or_not_an_object(self):
        for texto in ("no es json", "[]", '"texto"', "3", ""):
            with self.subTest(texto=texto):
                self.escribir("roles.json", texto)
                self.assertEqual(catalogo_roles(self.raiz), {})

    def test_should_return_empty_dict_when_the_shape_of_roles_is_wrong(self):
        formas = (
            {"roles": []},
            {"roles": {"qa": True}},
            {"roles": {"qa": {"fases": "9", "desactivable": True}}},
            {"roles": {"qa": {"fases": [9, "10"], "desactivable": True}}},
            {"roles": {"qa": {"fases": [9], "desactivable": "si"}}},
            {"roles": {"qa": {"fases": [True], "desactivable": True}}},
        )
        for catalogo in formas:
            with self.subTest(catalogo=catalogo):
                self.escribir("roles.json", json.dumps(catalogo))
                self.assertEqual(catalogo_roles(self.raiz), {})

    def test_should_return_empty_dict_when_the_shape_of_compuertas_is_wrong(self):
        formas = (
            {"roles": CATALOGO["roles"], "compuertas": {}},
            {"roles": CATALOGO["roles"], "compuertas": ["texto"]},
            {"roles": CATALOGO["roles"], "compuertas": [{"id": "x", "fase": "8", "requiere": None}]},
            {"roles": CATALOGO["roles"], "compuertas": [{"id": "x", "fase": 8, "requiere": 3}]},
            {"roles": CATALOGO["roles"], "compuertas": [{"id": "x", "fase": 8}]},
        )
        for catalogo in formas:
            with self.subTest(catalogo=catalogo):
                self.escribir("roles.json", json.dumps(catalogo))
                self.assertEqual(catalogo_roles(self.raiz), {})

    def test_should_return_the_catalog_when_compuertas_are_well_formed(self):
        catalogo = {**CATALOGO, "compuertas": [{"id": "a", "fase": 8, "requiere": "qa"},
                                               {"id": "b", "fase": 4, "requiere": None}]}
        self.escribir("roles.json", json.dumps(catalogo))
        self.assertEqual(catalogo_roles(self.raiz), catalogo)


class RolesDesactivadosConCatalogoTest(RaizTemporal):
    def setUp(self):
        super().setUp()
        (self.raiz / ".agents").mkdir()
        for rol in CATALOGO["roles"]:
            (self.raiz / ".agents" / f"{rol}.agent.md").write_text("x", encoding="utf-8")
        self.escribir("roles.json", json.dumps(CATALOGO))

    def ajustes(self, roles: dict) -> None:
        self.escribir("settings.json", json.dumps({"roles": roles}))

    def test_should_accept_a_disableable_role_when_it_is_disabled(self):
        self.ajustes({"qa": False})
        self.assertEqual(roles_desactivados(self.raiz), (frozenset({"qa"}), None))

    def test_should_reject_orquestador_when_the_catalog_says_it_is_not_disableable(self):
        self.ajustes({"orquestador": False})
        desactivados, motivo = roles_desactivados(self.raiz)
        self.assertIsNone(desactivados)
        self.assertIn("el orquestador no se desactiva", motivo)

    def test_should_reject_any_role_marked_not_disableable_in_the_catalog(self):
        self.ajustes({"revisor": False})
        desactivados, motivo = roles_desactivados(self.raiz)
        self.assertIsNone(desactivados)
        self.assertIn("revisor", motivo)

    def test_should_return_a_reason_when_the_catalog_cannot_be_read(self):
        self.ajustes({"qa": False})
        (self.raiz / "roles.json").unlink()
        desactivados, motivo = roles_desactivados(self.raiz)
        self.assertIsNone(desactivados)
        self.assertIn("roles.json", motivo)

    def test_should_return_a_reason_without_raising_when_the_catalog_shape_is_invalid(self):
        self.ajustes({"qa": False})
        for catalogo in ({"roles": []}, {"roles": {"qa": True}}, {"roles": {"qa": {"fases": "9", "desactivable": True}}}):
            with self.subTest(catalogo=catalogo):
                self.escribir("roles.json", json.dumps(catalogo))
                desactivados, motivo = roles_desactivados(self.raiz)
                self.assertIsNone(desactivados)
                self.assertIn("roles.json", motivo)


if __name__ == "__main__":
    unittest.main()
