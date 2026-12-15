"""Pruebas de `libreria_diseno`: lectura de `design.library` en `settings.json`."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HOOKS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HOOKS))

import comun  # noqa: E402

LIBRERIAS = ("design-taste-frontend", "frontend-design", "web-design-guidelines", "awwwards-web-design", "ui-ux-pro-max", "impeccable")


class LibreriaDisenoTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)

    def ajustar(self, ajustes) -> None:
        texto = ajustes if isinstance(ajustes, str) else json.dumps(ajustes)
        (self.raiz / "settings.json").write_text(texto, encoding="utf-8")

    def test_should_return_ninguna_when_settings_has_no_design_block(self):
        self.ajustar({"herdr": {"enabled": False}})
        self.assertEqual(comun.libreria_diseno(self.raiz), ("ninguna", None))

    def test_should_return_ninguna_when_settings_file_is_absent(self):
        self.assertEqual(comun.libreria_diseno(self.raiz), ("ninguna", None))

    def test_should_return_ninguna_when_design_has_no_library(self):
        self.ajustar({"design": {}})
        self.assertEqual(comun.libreria_diseno(self.raiz), ("ninguna", None))

    def test_should_return_each_known_library_when_it_is_chosen(self):
        for lib in LIBRERIAS:
            with self.subTest(lib=lib):
                self.ajustar({"design": {"library": lib}})
                self.assertEqual(comun.libreria_diseno(self.raiz), (lib, None))

    def test_should_return_ninguna_when_library_is_ninguna(self):
        self.ajustar({"design": {"library": "ninguna"}})
        self.assertEqual(comun.libreria_diseno(self.raiz), ("ninguna", None))

    def test_should_return_a_reason_when_library_is_unknown(self):
        self.ajustar({"design": {"library": "foo"}})
        valor, motivo = comun.libreria_diseno(self.raiz)
        self.assertIsNone(valor)
        self.assertIn("foo", motivo)

    def test_should_return_a_reason_when_library_is_not_a_string(self):
        for dato in (["impeccable"], True, None, 1):
            with self.subTest(dato=dato):
                self.ajustar({"design": {"library": dato}})
                valor, motivo = comun.libreria_diseno(self.raiz)
                self.assertIsNone(valor)
                self.assertIsNotNone(motivo)

    def test_should_return_a_reason_when_design_is_not_an_object(self):
        self.ajustar({"design": "impeccable"})
        valor, motivo = comun.libreria_diseno(self.raiz)
        self.assertIsNone(valor)
        self.assertIsNotNone(motivo)

    def test_should_return_a_reason_when_settings_is_unreadable(self):
        self.ajustar("{")
        valor, motivo = comun.libreria_diseno(self.raiz)
        self.assertIsNone(valor)
        self.assertIsNotNone(motivo)

    def test_should_list_the_five_libraries(self):
        self.assertEqual(set(comun.LIBRERIAS_DISENO), set(LIBRERIAS))


if __name__ == "__main__":
    unittest.main()
