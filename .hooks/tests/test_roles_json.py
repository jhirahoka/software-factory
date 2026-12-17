"""Pruebas del catálogo `roles.json`: coherencia con `.agents/`, `settings.json` y las fases del SDLC."""

import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / ".hooks"))

from comun import roles_de_fabrica  # noqa: E402

ACCIONES = {"sesion-principal", "omitir"}


def leer(nombre: str) -> dict:
    return json.loads((RAIZ / nombre).read_text(encoding="utf-8-sig"))


class RolesJsonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogo = leer("roles.json")
        cls.roles = cls.catalogo["roles"]

    def test_los_roles_coinciden_con_los_agentes(self):
        self.assertEqual(set(self.roles), set(roles_de_fabrica(RAIZ)))

    def test_orquestador_no_se_desactiva(self):
        self.assertIs(self.roles["orquestador"]["desactivable"], False)
        self.assertNotIn("sin_rol", self.roles["orquestador"])

    def test_todo_rol_desactivable_dice_que_pasa_con_su_fase(self):
        for rol, datos in self.roles.items():
            if not datos["desactivable"]:
                continue
            with self.subTest(rol=rol):
                self.assertIn(datos["sin_rol"]["accion"], ACCIONES)
                self.assertTrue(datos["sin_rol"]["nota"])

    def test_settings_solo_nombra_roles_desactivables(self):
        desactivables = {rol for rol, datos in self.roles.items() if datos["desactivable"]}
        self.assertLessEqual(set(leer("settings.json").get("roles", {})), desactivables)

    def test_las_fases_son_de_1_a_11_y_todas_tienen_rol(self):
        self.assertEqual(set(self.catalogo["fases"]), {str(n) for n in range(1, 12)})
        cubiertas = set()
        for rol, datos in self.roles.items():
            fases = datos["fases"]
            with self.subTest(rol=rol):
                self.assertTrue(fases)
                self.assertTrue(all(isinstance(f, int) and 1 <= f <= 11 for f in fases))
            cubiertas.update(fases)
        self.assertEqual(cubiertas, set(range(1, 12)))

    def test_las_compuertas_dependen_de_roles_existentes(self):
        ids = [c["id"] for c in self.catalogo["compuertas"]]
        self.assertEqual(len(ids), len(set(ids)))
        for compuerta in self.catalogo["compuertas"]:
            with self.subTest(compuerta=compuerta["id"]):
                self.assertTrue(compuerta["texto"])
                self.assertIn(str(compuerta["fase"]), self.catalogo["fases"])
                requiere = compuerta["requiere"]
                self.assertTrue(requiere is None or requiere in self.roles)


if __name__ == "__main__":
    unittest.main()
