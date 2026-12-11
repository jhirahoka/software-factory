"""Pruebas de la compuerta de delegación, sobre una copia temporal de la fábrica."""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1]
REQUERIMIENTO = ".specs/mi.proyecto/001-requerimiento"
SPEC = "# Spec\n\n## Preguntas abiertas\n\nNinguna.\n"


class CompuertaDelegacionTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        (self.raiz / ".hooks").mkdir()
        for script in HOOKS.glob("*.py"):
            shutil.copy(script, self.raiz / ".hooks")
        self.carpeta = self.raiz / REQUERIMIENTO
        (self.carpeta / "evidencias").mkdir(parents=True)
        self.spec(SPEC)
        (self.raiz / ".agents").mkdir()
        for rol in ("arquitecto", "revisor", "orquestador"):
            (self.raiz / ".agents" / f"{rol}.agent.md").write_text("x", encoding="utf-8")
        self.herdr(False)

    def herdr(self, activado: bool) -> None:
        ajustes = json.dumps({"herdr": {"enabled": activado}})
        (self.raiz / "settings.json").write_text(ajustes, encoding="utf-8")

    def spec(self, texto: str) -> None:
        (self.carpeta / "spec.md").write_bytes(texto.encode("utf-8"))

    def evidencia(self, nombre: str) -> None:
        (self.carpeta / "evidencias" / nombre).write_text("x", encoding="utf-8")

    def ejecutar(self, entrada) -> subprocess.CompletedProcess:
        texto = entrada if isinstance(entrada, str) else json.dumps(entrada)
        return subprocess.run(
            [sys.executable, str(self.raiz / ".hooks" / "compuerta_delegacion.py")],
            input=texto.encode("utf-8"), capture_output=True, cwd=tempfile.gettempdir(),
        )

    def delegar(self, rol: str, prompt: str) -> int:
        entrada = {"tool_name": "Agent", "tool_input": {"subagent_type": rol, "prompt": prompt}}
        return self.ejecutar(entrada).returncode

    def planificar(self) -> int:
        return self.delegar("arquitecto", f"Planifica {REQUERIMIENTO}")

    def test_permite_planificar_sin_preguntas_abiertas(self):
        for texto in (SPEC, SPEC.replace("\n", "\r\n"), "﻿" + SPEC, SPEC + "\n## Notas\n\n¿algo?\n"):
            with self.subTest(texto=texto):
                self.spec(texto)
                self.assertEqual(self.planificar(), 0)

    def test_bloquea_planificar_con_preguntas_abiertas_o_sin_marcador(self):
        for texto in (SPEC.replace("Ninguna.", "- ¿Quién aprueba?"), SPEC.replace("Ninguna.", "Ninguna.\n- ¿Y?"),
                      SPEC.replace("Ninguna.", ""), "# Spec\n\nNinguna.\n"):
            with self.subTest(texto=texto):
                self.spec(texto)
                self.assertEqual(self.planificar(), 2)

    def test_bloquea_implementar_sin_evidencia_de_pruebas_y_lo_explica(self):
        self.evidencia("revision.md")
        entrada = {"tool_input": {"subagent_type": "desarrollador-angular", "prompt": f"Implementa {REQUERIMIENTO}"}}
        resultado = self.ejecutar(entrada)
        self.assertEqual(resultado.returncode, 2)
        self.assertIn("pruebas-unitarias", resultado.stderr.decode("utf-8"))

    def test_permite_implementar_con_evidencia_de_pruebas(self):
        self.evidencia("pruebas-unitarias-rojo.md")
        self.assertEqual(self.delegar("desarrollador-angular", f"Implementa {REQUERIMIENTO}"), 0)

    def test_reconoce_la_ruta_absoluta_con_cualquier_separador_y_puntuacion(self):
        absoluta = str(self.carpeta)
        for ruta in (absoluta, absoluta.replace("\\", "/"), f"`{REQUERIMIENTO}/spec.md`.",
                     REQUERIMIENTO.replace("/", "\\") + "\\", f"({REQUERIMIENTO})."):
            with self.subTest(ruta):
                self.assertEqual(self.delegar("arquitecto", f"Planifica {ruta}"), 0)

    def test_bloquea_sin_ruta_o_con_una_carpeta_inexistente(self):
        for prompt in ("Planifica el login", "Planifica .specs/", "Planifica .specs/mi.proyecto/002-otro",
                       f"Planifica {REQUERIMIENTO} y .specs/mi.proyecto/002-otro"):
            for rol in ("arquitecto", "desarrollador-angular"):
                with self.subTest(prompt, rol=rol):
                    self.assertEqual(self.delegar(rol, prompt), 2)

    def test_no_comprueba_otros_roles(self):
        for rol in ("pruebas-unitarias", "revisor", "general-purpose", None):
            with self.subTest(rol):
                self.assertEqual(self.delegar(rol, "sin ruta"), 0)

    def test_aplica_la_compuerta_a_la_entrada_de_copilot(self):
        for prompt, esperado in (("sin ruta", 2), (f"Planifica {REQUERIMIENTO}", 0)):
            argumentos = {"agent_type": "arquitecto", "prompt": prompt}
            for valor in (argumentos, json.dumps(argumentos)):
                with self.subTest(prompt, tipo=type(valor).__name__):
                    resultado = self.ejecutar({"toolName": "task", "toolArgs": valor})
                    self.assertEqual(resultado.returncode, esperado)

    def enviar(self, comando: str, herramienta: str = "Bash") -> int:
        return self.ejecutar({"tool_name": herramienta, "tool_input": {"command": comando}}).returncode

    def test_aplica_la_compuerta_a_hc_send(self):
        for rol in ("arquitecto", "desarrollador-angular"):
            for mensaje, esperado in (("Planifica el login", 2), (f"Trabaja en {REQUERIMIENTO}", 0)):
                self.evidencia("pruebas-unitarias.md")
                for herramienta in ("Bash", "PowerShell"):
                    with self.subTest(mensaje, rol=rol, herramienta=herramienta):
                        self.assertEqual(self.enviar(f'hc send {rol} "{mensaje}"', herramienta), esperado)

    def test_aplica_la_compuerta_a_hc_send_en_copilot(self):
        for mensaje, esperado in (("sin ruta", 2), (f"Planifica {REQUERIMIENTO}", 0)):
            argumentos = {"command": f"hc send arquitecto '{mensaje}'"}
            for valor in (argumentos, json.dumps(argumentos)):
                with self.subTest(mensaje, tipo=type(valor).__name__):
                    resultado = self.ejecutar({"toolName": "powershell", "toolArgs": valor})
                    self.assertEqual(resultado.returncode, esperado)

    def test_reconoce_las_formas_de_hc_send(self):
        for comando in (
            'hc send --wait arquitecto "x"',
            'hc send --wait --timeout 300 --if idle --force --json arquitecto "x"',
            'hc send --timeout=300 arquitecto "x"',
            "hc --json send arquitecto x",
            'hc send "arquitecto" "x"',
            "hc send equipo/arquitecto 'x'",
            'hc.exe send arquitecto "x"',
            '& "C:\\Program Files\\herdr\\hc.exe" send arquitecto "x"',
            '/c/herdr-core/hc send arquitecto "x"',
            'cd x && hc send arquitecto "x"',
            'hc send --wait \\\n  arquitecto "x"',
            'hc send arquitecto "Planifica\nel login"',
        ):
            with self.subTest(comando):
                self.assertEqual(self.enviar(comando), 2)

    def test_permite_un_encargo_multilinea_con_la_carpeta(self):
        self.assertEqual(self.enviar(f"hc send arquitecto @'\nPlanifica:\n{REQUERIMIENTO}\n'@", "PowerShell"), 0)

    def test_evalua_cada_hc_send_con_su_propio_texto(self):
        con_carpeta = f'hc send arquitecto "Planifica {REQUERIMIENTO}"'
        for comando, esperado in (
            (f'{con_carpeta}; hc send desarrollador-angular "x"', 2),
            (f'hc send arquitecto "x"\n{con_carpeta}', 2),
            (f'{con_carpeta}\nhc send revisor "Revisa .specs/mi.proyecto/002-otro"', 0),
        ):
            with self.subTest(comando):
                self.assertEqual(self.enviar(comando), esperado)

    def test_permite_otros_destinos_y_las_menciones(self):
        for comando in (
            'hc send revisor "sin ruta"',
            'hc send t7 "Informe para arquitecto"',
            "hc wait arquitecto",
            "hc read --lines 50 arquitecto",
            'git commit -m "docs: usa hc send arquitecto"',
            'echo "hc send arquitecto x"',
        ):
            with self.subTest(comando):
                self.assertEqual(self.enviar(comando), 0)

    def test_permite_solo_el_mensaje_de_espera_completo_de_la_guia(self):
        guia = (HOOKS.parent / "guides" / "herdr-equipo.md").read_text(encoding="utf-8")
        espera = re.search(r"```text\n(El equipo está preparado en espera\..*?)\n```", guia, re.DOTALL)[1]
        for comando, esperado in (
            (f'hc send arquitecto "{espera}"', 0),
            (f'hc send desarrollador-angular "{espera}" --wait', 0),
            (f'hc send arquitecto "{espera}"\nhc send desarrollador-angular "{espera}"', 0),
            (f'hc send arquitecto "{espera} Planifica el login."', 2),
        ):
            with self.subTest(comando):
                self.assertEqual(self.enviar(comando), esperado)

    def test_con_herdr_bloquea_los_agentes_de_sesion_de_la_fabrica_y_remite_a_la_guia(self):
        self.herdr(True)
        for entrada in (
            {"tool_name": "Agent", "tool_input": {"subagent_type": "revisor", "prompt": "x"}},
            {"toolName": "task", "toolArgs": {"agent_type": "arquitecto", "prompt": f"Planifica {REQUERIMIENTO}"}},
        ):
            with self.subTest(entrada=entrada):
                resultado = self.ejecutar(entrada)
                self.assertEqual(resultado.returncode, 2)
                self.assertIn("guides/herdr-equipo.md", resultado.stderr.decode("utf-8"))

    def test_bloquea_si_no_puede_saber_si_herdr_esta_activado(self):
        ajustes = self.raiz / "settings.json"
        for texto in (None, "no es json", "[]", "{}", '{"herdr": {}}', '{"herdr": {"enabled": "false"}}'):
            with self.subTest(texto=texto):
                ajustes.unlink(missing_ok=True)
                if texto is not None:
                    ajustes.write_text(texto, encoding="utf-8")
                resultado = self.ejecutar({"tool_input": {"subagent_type": "revisor", "prompt": "x"}})
                self.assertEqual(resultado.returncode, 2)
                self.assertIn("settings.json", resultado.stderr.decode("utf-8"))
                self.assertEqual(self.delegar("general-purpose", "x"), 0)

    def test_entrega_el_motivo_a_copilot_en_su_formato(self):
        self.herdr(True)
        resultado = self.ejecutar({"toolName": "task", "toolArgs": {"agent_type": "revisor", "prompt": "x"}})
        salida = json.loads(resultado.stdout.decode("utf-8"))
        self.assertEqual(salida["permissionDecision"], "deny")
        self.assertIn("guides/herdr-equipo.md", salida["permissionDecisionReason"])

    def test_con_herdr_permite_el_orquestador_los_agentes_genericos_y_hc_send(self):
        self.herdr(True)
        for rol in ("orquestador", "general-purpose", "Explore", None):
            with self.subTest(rol):
                self.assertEqual(self.delegar(rol, "x"), 0)
        self.assertEqual(self.enviar('hc send revisor "Revisa el hook"'), 0)

    def test_sin_herdr_permite_los_agentes_de_sesion(self):
        self.herdr(False)
        self.assertEqual(self.delegar("revisor", "x"), 0)

    def test_permite_entradas_ilegibles(self):
        for entrada in ("", "no es json", "[]", {}, {"toolArgs": "x"}):
            with self.subTest(entrada=entrada):
                self.assertEqual(self.ejecutar(entrada).returncode, 0)


if __name__ == "__main__":
    unittest.main()
