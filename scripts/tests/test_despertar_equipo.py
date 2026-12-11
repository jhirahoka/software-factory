"""Pruebas de `despertar_equipo.py` con `hc` y `herdr-app` simulados."""

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import despertar_equipo  # noqa: E402

ROLES = ("analista-requisitos", "disenador-ui-ux", "orquestador", "qa", "revisor")
ESPACIO = "sp1"


class HerdrFalso:
    """Estado mínimo de Herdr: terminales de `hc` y pestañas de la ventana."""

    def __init__(self):
        self.llamadas = []
        self.estado = {"space": ESPACIO, "errors": []}
        self.terminales = []
        self.pestanas = []
        self.fallos = set()
        self.crea_pestana = True

    def __call__(self, *orden: str) -> str:
        self.llamadas.append(list(orden))
        clave = " ".join(orden[:3] if orden[1] == "do" else orden[:2])
        if clave in self.fallos:
            raise despertar_equipo.ErrorHerdr(f"falló {clave}")
        if clave == "herdr-app status":
            return json.dumps(self.estado)
        if clave == "herdr-app ls":
            return json.dumps({"spaces": [{"id": ESPACIO, "tabs": self.pestanas}]})
        if clave == "hc ls":
            return json.dumps({"terminals": self.terminales})
        if clave == "hc run":
            nombre = orden[orden.index("--name") + 1]
            direccion = f"t{len(self.terminales) + 1}"
            self.terminales.append({"address": direccion, "name": nombre, "state": "live"})
            if self.crea_pestana:
                self.pestanas.append(
                    {"id": f"tb-{direccion}", "name": "9", "terminals": [{"terminal": direccion}]}
                )
            return json.dumps({"address": direccion, "name": nombre})
        return "{}"

    def ordenes(self, *prefijo: str) -> list[list[str]]:
        return [o for o in self.llamadas if o[: len(prefijo)] == list(prefijo)]


class DespertarEquipoTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        (self.raiz / ".agents").mkdir()
        for rol in ROLES:
            (self.raiz / ".agents" / f"{rol}.agent.md").write_text("", encoding="utf-8")
        self.ajustes()
        self.herdr = HerdrFalso()

    def ajustes(self, herdr=True, ux=True) -> None:
        contenido = {"herdr": herdr, "ux-designer": ux}
        (self.raiz / "settings.json").write_text(json.dumps(contenido), encoding="utf-8")

    def despertar(self, *roles: str) -> tuple[int, str]:
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(salida):
            codigo = despertar_equipo.main(list(roles), self.raiz, self.herdr, pausa=lambda _: None)
        return codigo, salida.getvalue()

    def creados(self) -> list[str]:
        return [o[o.index("--name") + 1] for o in self.herdr.ordenes("hc", "run")]

    def test_crea_terminal_con_el_nombre_del_rol_y_renombra_su_pestana(self):
        codigo, salida = self.despertar("qa")
        self.assertEqual(codigo, 0, salida)
        self.assertEqual(
            self.herdr.ordenes("hc", "run"),
            [["hc", "run", "--bg", "--json", "--name", "qa", "--cwd", str(self.raiz),
              "--outlive-parent", "--label", f"herdr.space={ESPACIO}",
              "copilot --agent qa --autopilot --yolo --name qa"]],
        )
        self.assertEqual(
            self.herdr.ordenes("herdr-app", "do"),
            [["herdr-app", "do", "tab.rename", "--id", "tb-t1", "--name", "qa"]],
        )
        self.assertIn("qa: creado", salida)

    def test_sin_argumentos_prepara_todos_menos_el_orquestador(self):
        codigo, salida = self.despertar()
        self.assertEqual(codigo, 0, salida)
        self.assertEqual(self.creados(), ["analista-requisitos", "disenador-ui-ux", "qa", "revisor"])

    def test_sin_argumentos_omite_el_disenador_si_ux_designer_es_false(self):
        self.ajustes(ux=False)
        self.despertar()
        self.assertEqual(self.creados(), ["analista-requisitos", "qa", "revisor"])

    def test_rechaza_roles_desconocidos_o_el_orquestador_sin_crear_nada(self):
        for rol in ("inventado", "orquestador"):
            with self.subTest(rol=rol):
                codigo, salida = self.despertar("qa", rol)
                self.assertEqual(codigo, 1)
                self.assertIn(rol, salida)
                self.assertEqual(self.creados(), [])

    def test_no_repite_un_rol_pedido_dos_veces(self):
        self.despertar("qa", "qa")
        self.assertEqual(self.creados(), ["qa"])

    def test_con_herdr_false_no_toca_herdr(self):
        self.ajustes(herdr=False)
        codigo, salida = self.despertar("qa")
        self.assertEqual(codigo, 1)
        self.assertIn("herdr", salida)
        self.assertEqual(self.herdr.llamadas, [])

    def test_ajustes_ilegibles_son_un_error(self):
        (self.raiz / "settings.json").write_text("{", encoding="utf-8")
        codigo, salida = self.despertar("qa")
        self.assertEqual(codigo, 1)
        self.assertIn("settings.json", salida)

    def test_sin_herdr_utilizable_no_crea_nada(self):
        casos = {
            "la inspección falla": lambda h: h.fallos.add("herdr-app status"),
            "hay errores": lambda h: h.estado.update(errors=["mod roto"]),
            "no hay espacio activo": lambda h: h.estado.update(space=None),
        }
        for caso, preparar in casos.items():
            with self.subTest(caso=caso):
                self.herdr = HerdrFalso()
                preparar(self.herdr)
                codigo, _ = self.despertar("qa")
                self.assertEqual(codigo, 1)
                self.assertEqual(self.creados(), [])

    def test_reutiliza_la_terminal_viva_con_el_nombre_del_rol(self):
        self.herdr.terminales.append({"address": "t7", "name": "qa", "state": "live"})
        codigo, salida = self.despertar("qa")
        self.assertEqual(codigo, 0, salida)
        self.assertEqual(self.creados(), [])
        self.assertIn("qa: reutilizado", salida)

    def test_no_toca_una_pestana_con_el_nombre_del_rol_sin_su_terminal(self):
        self.herdr.pestanas.append({"id": "tb0", "name": "qa", "terminals": [{"terminal": "t9"}]})
        codigo, salida = self.despertar("qa", "revisor")
        self.assertEqual(codigo, 1)
        self.assertIn("qa: error", salida)
        self.assertEqual(self.creados(), ["revisor"])

    def test_informa_si_no_aparece_la_pestana(self):
        self.herdr.crea_pestana = False
        codigo, salida = self.despertar("qa")
        self.assertEqual(codigo, 1)
        self.assertIn("qa: error", salida)
        self.assertEqual(self.herdr.ordenes("herdr-app", "do"), [])

    def test_un_fallo_en_un_rol_no_detiene_los_demas(self):
        self.herdr.fallos.add("herdr-app do tab.rename")
        codigo, salida = self.despertar("qa", "revisor")
        self.assertEqual(codigo, 1)
        self.assertEqual(self.creados(), ["qa", "revisor"])
        self.assertIn("revisor: error", salida)


if __name__ == "__main__":
    unittest.main()
