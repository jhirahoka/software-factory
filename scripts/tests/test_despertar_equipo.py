"""Pruebas de `despertar_equipo.py` con `hc` y `herdr-app` simulados."""

import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import despertar_equipo  # noqa: E402

ROLES = ("analista-requisitos", "disenador-ui-ux", "orquestador", "qa", "revisor")
ESPACIO = "sp1"


def copilot(rol: str) -> str:
    """Comando de Copilot en Windows: la variable le dice al hook qué rol limitar."""
    return f"set FACTORY_ROL={rol}&&copilot --agent {rol} --autopilot --yolo --name {rol}"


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
        windows = mock.patch.object(despertar_equipo, "WINDOWS", True, create=True)
        windows.start()
        self.addCleanup(windows.stop)

    def ajustes(self, herdr=True, ux=True, agentes=None) -> None:
        contenido = {"herdr": {"enabled": herdr, **(agentes or {})}, "ux-designer": ux}
        (self.raiz / "settings.json").write_text(json.dumps(contenido), encoding="utf-8")

    def despertar(self, *roles: str) -> tuple[int, str]:
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida), contextlib.redirect_stderr(salida):
            codigo = despertar_equipo.main(list(roles), self.raiz, self.herdr, pausa=lambda _: None)
        return codigo, salida.getvalue()

    def creados(self) -> list[str]:
        return [o[o.index("--name") + 1] for o in self.herdr.ordenes("hc", "run")]

    def comandos(self) -> list[str]:
        return [o[-1] for o in self.herdr.ordenes("hc", "run")]

    def test_crea_terminal_con_el_nombre_del_rol_y_renombra_su_pestana(self):
        codigo, salida = self.despertar("qa")
        self.assertEqual(codigo, 0, salida)
        self.assertEqual(
            self.herdr.ordenes("hc", "run"),
            [["hc", "run", "--bg", "--json", "--name", "qa", "--cwd", str(self.raiz),
              "--outlive-parent", "--label", f"herdr.space={ESPACIO}",
              copilot("qa")]],
        )
        self.assertEqual(
            self.herdr.ordenes("herdr-app", "do"),
            [["herdr-app", "do", "tab.rename", "--id", "tb-t1", "--name", "qa"]],
        )
        self.assertIn("qa: creado", salida)

    def test_cada_ajuste_de_agente_produce_su_comando(self):
        claude = "claude --agent qa --permission-mode auto --name qa"
        casos = [
            ({}, copilot("qa")),
            ({"cli": "copilot", "model": "auto"}, f"{copilot('qa')} --model auto"),
            ({"model": "claude-opus-5.5"}, f"{copilot('qa')} --model claude-opus-5.5"),
            ({"cli": "claude"}, claude),
            ({"cli": "claude", "model": "opus"}, f"{claude} --model opus"),
            ({"cli": "claude", "model": "auto"}, claude),
        ]
        for ajuste, esperado in casos:
            with self.subTest(ajuste=ajuste):
                self.herdr = HerdrFalso()
                self.ajustes(agentes={"roles": {"qa": ajuste}})
                codigo, salida = self.despertar("qa")
                self.assertEqual(codigo, 0, salida)
                self.assertEqual(self.comandos(), [esperado])

    def test_fuera_de_windows_la_variable_del_rol_usa_sintaxis_posix(self):
        with mock.patch.object(despertar_equipo, "WINDOWS", False, create=True):
            self.despertar("qa")
        self.assertEqual(self.comandos(), ["FACTORY_ROL=qa copilot --agent qa --autopilot --yolo --name qa"])

    def test_cada_rol_usa_su_propia_cli_y_modelo(self):
        self.ajustes(agentes={"roles": {"qa": {"cli": "claude", "model": "haiku"}, "revisor": {"model": "gpt-6-sol"}}})
        self.despertar("qa", "revisor")
        self.assertEqual(
            self.comandos(),
            ["claude --agent qa --permission-mode auto --name qa --model haiku",
             f"{copilot('revisor')} --model gpt-6-sol"],
        )

    def test_cada_rol_hereda_de_defaults_lo_que_no_define(self):
        claude = "claude --agent qa --permission-mode auto --name qa"
        casos = [
            ({"cli": "claude", "model": "opus"}, None, f"{claude} --model opus"),
            ({"cli": "claude", "model": "opus"}, {"model": "haiku"}, f"{claude} --model haiku"),
            ({"cli": "claude", "model": "opus"}, {"cli": "claude"}, f"{claude} --model opus"),
            # Un modelo solo vale para su CLI: al cambiarla no se hereda.
            ({"cli": "claude", "model": "opus"}, {"cli": "copilot"}, copilot("qa")),
            ({"model": "gpt-6-sol"}, {"cli": "claude"}, claude),
        ]
        for comunes, propio, esperado in casos:
            with self.subTest(comunes=comunes, propio=propio):
                self.herdr = HerdrFalso()
                roles = {} if propio is None else {"qa": propio}
                self.ajustes(agentes={"defaults": comunes, "roles": roles})
                codigo, salida = self.despertar("qa")
                self.assertEqual(codigo, 0, salida)
                self.assertEqual(self.comandos(), [esperado])

    def test_ajustes_de_agentes_no_validos_no_tocan_herdr(self):
        def rol(ajuste):
            return {"roles": {"qa": ajuste}}

        casos = {
            "cli desconocida": (rol({"cli": "otra"}), "cli"),
            "cli no textual": (rol({"cli": ["claude"]}), "cli"),
            "modelo no textual": (rol({"model": 5}), "model"),
            "modelo con espacios": (rol({"model": "opus --yolo"}), "model"),
            "modelo con metacaracteres": (rol({"model": "opus;calc"}), "model"),
            "modelo que parece una opción": (rol({"model": "--yolo"}), "model"),
            "clave desconocida": (rol({"modelo": "opus"}), "modelo"),
            "rol inexistente": ({"roles": {"inventado": {}}}, "inventado"),
            "ajuste que no es un objeto": (rol("claude"), "qa"),
            "defaults no válidos": ({"defaults": {"cli": "otra"}}, "defaults"),
            "roles que no es un objeto": ({"roles": ["qa"]}, "roles"),
            "rol fuera de roles": ({"qa": {}}, "qa"),
        }
        for caso, (agentes, mencion) in casos.items():
            with self.subTest(caso=caso):
                self.herdr = HerdrFalso()
                self.ajustes(agentes=agentes)
                codigo, salida = self.despertar("revisor")
                self.assertEqual(codigo, 1, salida)
                self.assertIn(mencion, salida)
                self.assertEqual(self.herdr.llamadas, [])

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

    def test_herdr_sin_enabled_booleano_es_un_error(self):
        for herdr in (True, {}, {"enabled": "true"}, ["enabled"]):
            with self.subTest(herdr=herdr):
                contenido = {"herdr": herdr, "ux-designer": True}
                (self.raiz / "settings.json").write_text(json.dumps(contenido), encoding="utf-8")
                codigo, salida = self.despertar("qa")
                self.assertEqual(codigo, 1)
                self.assertIn("herdr.enabled", salida)
                self.assertEqual(self.herdr.llamadas, [])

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
