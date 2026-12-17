"""Pruebas de los adaptadores de agente que genera `verificar_sincronia.py`."""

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

MODELOS = {"revisor": "opus", "devops": "claude-haiku-5-5"}


class ModeloPorRol(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        for relativa in (".agents/revisor.agent.md", ".agents/devops.agent.md",
                         ".agents/qa.agent.md", ".agents/skills/uno/SKILL.md"):
            ruta = self.raiz / relativa
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_text("---\nname: x\ndescription: Algo.\n---\n", encoding="utf-8")

    def ajustar(self, ajustes) -> None:
        texto = ajustes if isinstance(ajustes, str) else json.dumps(ajustes)
        (self.raiz / "settings.json").write_text(texto, encoding="utf-8")

    def verificar(self, regenerar: bool = False) -> list[str]:
        with contextlib.redirect_stdout(io.StringIO()):
            return verificar_sincronia.verificar_adaptadores(self.raiz, regenerar)

    def test_descubre_skills_en_agents_skills_y_genera_adaptadores(self):
        self.assertIn("uno", verificar_sincronia.fuentes(self.raiz)[1])
        self.assertEqual(self.verificar(regenerar=True), [])
        for ruta in (".claude/skills/uno/SKILL.md", ".github/skills/uno/SKILL.md"):
            with self.subTest(ruta):
                self.assertTrue((self.raiz / ruta).exists())

    def modelo(self, relativa: str) -> str | None:
        return verificar_sincronia.leer_frontmatter(self.raiz / relativa).get("model")

    def test_el_adaptador_incluye_la_definicion_con_los_enlaces_ajustados(self):
        fuente = self.raiz / ".agents/qa.agent.md"
        cuerpo = "Eres qa {x}.\n\n- Sigue [esto](../.agents/skills/uno/SKILL.md) y [aquello](../README.md#a).\n"
        fuente.write_text("---\nname: qa\ndescription: Algo.\n---\n\n" + cuerpo, encoding="utf-8")
        self.verificar(regenerar=True)
        for ruta in (".claude/agents/qa.md", ".github/agents/qa.agent.md"):
            with self.subTest(ruta):
                texto = (self.raiz / ruta).read_text(encoding="utf-8")
                self.assertIn("Eres qa {x}.", texto)
                self.assertIn("[esto](../../.agents/skills/uno/SKILL.md) y [aquello](../../README.md#a)", texto)
                self.assertTrue(texto.endswith(".\n"))
        self.assertEqual(self.verificar(), [])
        fuente.write_text(fuente.read_text(encoding="utf-8") + "- Otra regla.\n", encoding="utf-8")
        self.assertEqual(len(self.verificar()), 2)

    def test_claude_lleva_el_modelo_configurado(self):
        self.ajustar({"claude": {"models": MODELOS}})
        self.assertEqual(self.verificar(regenerar=True), [])
        self.assertEqual(self.modelo(".claude/agents/revisor.md"), "opus")
        self.assertEqual(self.modelo(".claude/agents/devops.md"), "claude-haiku-5-5")
        self.assertIsNone(self.modelo(".claude/agents/qa.md"))
        self.assertEqual(self.verificar(), [])

    def test_copilot_lleva_su_propio_modelo_y_los_skills_ninguno(self):
        self.ajustar({"claude": {"models": MODELOS}, "copilot": {"models": {"revisor": "auto"}}})
        self.assertEqual(self.verificar(regenerar=True), [])
        self.assertEqual(self.modelo(".github/agents/revisor.agent.md"), "auto")
        self.assertEqual(self.modelo(".claude/agents/revisor.md"), "opus")
        for ruta in (".github/agents/devops.agent.md", ".claude/skills/uno/SKILL.md",
                     ".github/skills/uno/SKILL.md"):
            with self.subTest(ruta):
                self.assertIsNone(self.modelo(ruta))

    def test_auto_no_se_escribe_en_claude(self):
        self.ajustar({"claude": {"models": {"revisor": "auto"}}})
        self.assertEqual(self.verificar(regenerar=True), [])
        self.assertIsNone(self.modelo(".claude/agents/revisor.md"))

    def test_un_error_en_copilot_no_frena_a_claude(self):
        self.ajustar({"claude": {"models": MODELOS}, "copilot": {"models": {"revisr": "auto"}}})
        problemas = self.verificar(regenerar=True)
        self.assertEqual(len(problemas), 1)
        self.assertIn("copilot.models", problemas[0])
        self.assertEqual(self.modelo(".claude/agents/revisor.md"), "opus")
        self.assertFalse((self.raiz / ".github/agents/revisor.agent.md").exists())

    def test_cambiar_el_ajuste_desincroniza_el_adaptador(self):
        self.ajustar({"claude": {"models": MODELOS}})
        self.verificar(regenerar=True)
        self.ajustar({"claude": {"models": {**MODELOS, "revisor": "sonnet"}}})
        self.assertEqual(self.verificar(), ["adaptador desincronizado: .claude/agents/revisor.md"])

    def test_sin_ajuste_no_se_fija_modelo(self):
        for ajustes in (None, {"roles": {}}):
            with self.subTest(ajustes=ajustes):
                if ajustes:
                    self.ajustar(ajustes)
                self.assertEqual(self.verificar(regenerar=True), [])
                self.assertIsNone(self.modelo(".claude/agents/revisor.md"))

    def test_un_ajuste_erroneo_se_avisa_y_no_toca_el_adaptador(self):
        self.ajustar({"claude": {"models": MODELOS}})
        self.verificar(regenerar=True)
        erroneos = ("no es json", [], {"claude": []}, {"claude": {"models": []}},
                    {"claude": {"models": {"revisr": "opus"}}},
                    {"claude": {"models": {"revisor": "opus\nname: otro"}}},
                    {"claude": {"models": {"revisor": 5}}})
        for ajustes in erroneos:
            with self.subTest(ajustes=ajustes):
                self.ajustar(ajustes)
                problemas = self.verificar(regenerar=True)
                self.assertEqual(len(problemas), 1)
                self.assertIn("settings.json", problemas[0])
                self.assertEqual(self.modelo(".claude/agents/revisor.md"), "opus")

DUENO = ".agents/skills/sdlc-tdd/SKILL.md"


class ReglasDuplicadas(unittest.TestCase):
    TEXTO = "No implementes antes de las pruebas."

    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        self.catalogo({"compuertas": [{"id": "pruebas-antes", "texto": self.TEXTO}]})
        self.escribir(DUENO, f"- {self.TEXTO[:-1]}, si está activo.\n")

    def catalogo(self, datos) -> None:
        texto = datos if isinstance(datos, str) else json.dumps(datos)
        (self.raiz / "roles.json").write_text(texto, encoding="utf-8")

    def escribir(self, relativa: str, texto: str) -> None:
        ruta = self.raiz / relativa
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(texto, encoding="utf-8")

    def test_otro_dueno_se_detecta_aunque_cambie_el_formato(self):
        self.escribir("AGENTS.md", "- **NO implementes**  antes de las `pruebas`\n")
        self.escribir("README.md", "- No implementes antes de las pruebas, si el rol está activo.\n")
        problemas = verificar_sincronia.verificar_reglas_duplicadas(self.raiz)
        self.assertEqual(len(problemas), 2)
        self.assertTrue(all("pruebas-antes" in p for p in problemas))
        self.assertIn("AGENTS.md", problemas[0])
        self.assertIn("README.md", problemas[1])

    def test_los_duenos_y_los_adaptadores_no_cuentan(self):
        for ruta in (DUENO, "guides/inventario-reglas.md",
                     ".claude/agents/x.md", ".github/agents/x.agent.md"):
            self.escribir(ruta, self.TEXTO + "\n")
        self.assertEqual(verificar_sincronia.verificar_reglas_duplicadas(self.raiz), [])

    def test_una_compuerta_que_no_esta_literal_en_su_dueno_se_avisa(self):
        self.escribir(DUENO, "- No implementes, `si` quieres, antes de las pruebas.\n")
        problemas = verificar_sincronia.verificar_reglas_duplicadas(self.raiz)
        self.assertEqual(len(problemas), 1)
        self.assertIn("pruebas-antes", problemas[0])
        self.assertIn("sdlc-tdd", problemas[0])

    def test_sin_catalogo_no_hay_problemas_y_uno_ilegible_se_avisa(self):
        self.escribir("README.md", self.TEXTO)
        (self.raiz / "roles.json").unlink()
        self.assertEqual(verificar_sincronia.verificar_reglas_duplicadas(self.raiz), [])
        for ilegible in ("no es json", "[]", '{"compuertas": 5}'):
            with self.subTest(ilegible):
                self.catalogo(ilegible)
                self.assertEqual(len(verificar_sincronia.verificar_reglas_duplicadas(self.raiz)), 1)


if __name__ == "__main__":
    unittest.main()


class EnlacesInternos(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        (self.raiz / "guia.md").write_text("# Guía\n", encoding="utf-8")

    def readme(self, texto: str) -> None:
        (self.raiz / "README.md").write_text(texto, encoding="utf-8")

    def test_un_enlace_a_un_archivo_inexistente_es_un_problema(self):
        self.readme("[roto](falta.md)\n")
        problemas = verificar_sincronia.verificar_enlaces(self.raiz)
        self.assertEqual(len(problemas), 1)
        self.assertIn("README.md", problemas[0])
        self.assertIn("falta.md", problemas[0])

    def test_enlaces_validos_externos_y_anclas_no_son_problemas(self):
        self.readme("[a](guia.md) [b](guia.md#seccion) [c](https://ejemplo.com) [d](#aqui)\n")
        self.assertEqual(verificar_sincronia.verificar_enlaces(self.raiz), [])
