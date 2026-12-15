"""Pruebas de los adaptadores de las librerías de diseño que genera `verificar_sincronia.py`."""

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

LIBRERIAS = ("design-taste-frontend", "frontend-design", "web-design-guidelines", "awwwards-web-design", "ui-ux-pro-max", "impeccable")
IMPECCABLE_AGENTES = ("impeccable-documenter", "impeccable-finish-reviewer")


class LibreriasDisenoTest(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        self.escribir(".agents/revisor.agent.md", "---\nname: revisor\ndescription: Revisa.\n---\n\nCuerpo.\n")
        self.escribir(".agents/skills/diseno-frontend/SKILL.md", "---\nname: diseno-frontend\ndescription: Base.\n---\n")
        for lib in LIBRERIAS:
            self.escribir(f".agents/skills/{lib}/SKILL.md",
                          f"---\nname: {lib}\ndescription: Librería {lib}.\n---\n\n# {lib}\n")
        self.escribir(".agents/skills/impeccable/agents/impeccable-documenter.agent.md",
                      "---\nname: impeccable-documenter\ndescription: Documenta.\n---\n\n"
                      "Lee la [guía](../reference/doc.md).\n")
        self.escribir(".agents/skills/impeccable/agents/impeccable-finish-reviewer.agent.md",
                      "---\nname: impeccable-finish-reviewer\ndescription: Revisa.\n"
                      "disallowedTools: Write, Edit, NotebookEdit\n---\n\nRevisa la interfaz.\n")
        self.escribir(".agents/skills/impeccable/reference/doc.md", "# Guía\n")
        self.ajustar({"herdr": {"enabled": False}})

    def escribir(self, relativa: str, texto: str) -> None:
        ruta = self.raiz / relativa
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(texto, encoding="utf-8")

    def ajustar(self, ajustes) -> None:
        texto = ajustes if isinstance(ajustes, str) else json.dumps(ajustes)
        (self.raiz / "settings.json").write_text(texto, encoding="utf-8")

    def elegir(self, libreria) -> None:
        self.ajustar({"herdr": {"enabled": False}, "design": {"library": libreria}})

    def verificar(self, regenerar: bool = False) -> list[str]:
        with contextlib.redirect_stdout(io.StringIO()):
            return verificar_sincronia.verificar_adaptadores(self.raiz, regenerar)

    def existe(self, relativa: str) -> bool:
        return (self.raiz / relativa).exists()

    def texto(self, relativa: str) -> str:
        return (self.raiz / relativa).read_text(encoding="utf-8")

    def test_sin_bloque_design_solo_hay_adaptadores_de_skills_propios(self):
        self.assertEqual(self.verificar(regenerar=True), [])
        self.assertTrue(self.existe(".claude/skills/diseno-frontend/SKILL.md"))
        self.assertTrue(self.existe(".github/skills/diseno-frontend/SKILL.md"))
        for lib in LIBRERIAS:
            with self.subTest(lib=lib):
                self.assertFalse(self.existe(f".claude/skills/{lib}/SKILL.md"))
                self.assertFalse(self.existe(f".github/skills/{lib}/SKILL.md"))
        for nombre in IMPECCABLE_AGENTES:
            self.assertFalse(self.existe(f".claude/agents/{nombre}.md"))
            self.assertFalse(self.existe(f".github/agents/{nombre}.agent.md"))

    def test_elegir_una_libreria_genera_solo_esa(self):
        self.elegir("frontend-design")
        self.assertEqual(self.verificar(regenerar=True), [])
        self.assertTrue(self.existe(".claude/skills/frontend-design/SKILL.md"))
        self.assertTrue(self.existe(".github/skills/frontend-design/SKILL.md"))
        for lib in LIBRERIAS:
            if lib != "frontend-design":
                with self.subTest(lib=lib):
                    self.assertFalse(self.existe(f".claude/skills/{lib}/SKILL.md"))
        self.assertFalse(self.existe(".claude/agents/impeccable-documenter.md"))

    def test_impeccable_genera_su_skill_y_sus_agentes_en_ambas_plataformas(self):
        self.elegir("impeccable")
        self.assertEqual(self.verificar(regenerar=True), [])
        self.assertTrue(self.existe(".claude/skills/impeccable/SKILL.md"))
        self.assertTrue(self.existe(".github/skills/impeccable/SKILL.md"))
        for nombre in IMPECCABLE_AGENTES:
            with self.subTest(nombre=nombre):
                self.assertTrue(self.existe(f".claude/agents/{nombre}.md"))
                self.assertTrue(self.existe(f".github/agents/{nombre}.agent.md"))

    def test_cambiar_de_libreria_retira_la_anterior(self):
        self.elegir("impeccable")
        self.verificar(regenerar=True)
        self.elegir("frontend-design")
        self.assertEqual(self.verificar(regenerar=True), [])
        self.assertTrue(self.existe(".claude/skills/frontend-design/SKILL.md"))
        self.assertFalse(self.existe(".claude/skills/impeccable/SKILL.md"))
        self.assertFalse(self.existe(".github/skills/impeccable/SKILL.md"))
        for nombre in IMPECCABLE_AGENTES:
            self.assertFalse(self.existe(f".claude/agents/{nombre}.md"))
            self.assertFalse(self.existe(f".github/agents/{nombre}.agent.md"))

    def test_en_verificacion_una_libreria_no_elegida_se_informa_sin_borrarla(self):
        self.elegir("impeccable")
        self.verificar(regenerar=True)
        self.elegir("frontend-design")
        problemas = self.verificar()
        self.assertTrue(any("impeccable-documenter" in p for p in problemas), problemas)
        self.assertTrue(any("impeccable/SKILL.md" in p for p in problemas), problemas)
        self.assertTrue(self.existe(".claude/agents/impeccable-documenter.md"))

    def test_un_valor_desconocido_no_toca_las_librerias_y_se_avisa(self):
        self.elegir("impeccable")
        self.verificar(regenerar=True)
        self.elegir("foo")
        problemas = self.verificar(regenerar=True)
        self.assertEqual(len(problemas), 1, problemas)
        self.assertIn("settings.json", problemas[0])
        self.assertIn("foo", problemas[0])
        self.assertTrue(self.existe(".claude/agents/impeccable-documenter.md"))
        self.assertTrue(self.existe(".claude/skills/impeccable/SKILL.md"))

    def test_la_restriccion_de_herramientas_solo_va_al_adaptador_de_claude(self):
        self.elegir("impeccable")
        self.verificar(regenerar=True)
        claude = self.texto(".claude/agents/impeccable-finish-reviewer.md")
        self.assertIn("\ndisallowedTools: Write, Edit, NotebookEdit\n---\n", claude)
        self.assertNotIn("disallowedTools", self.texto(".github/agents/impeccable-finish-reviewer.agent.md"))

    def test_los_enlaces_del_agente_de_libreria_se_recalculan_desde_el_adaptador(self):
        self.elegir("impeccable")
        self.verificar(regenerar=True)
        self.assertIn("](../../.agents/skills/impeccable/reference/doc.md)",
                      self.texto(".claude/agents/impeccable-documenter.md"))
        self.assertIn("](../../.agents/skills/impeccable/reference/doc.md)",
                      self.texto(".github/agents/impeccable-documenter.agent.md"))

    def test_el_frontmatter_de_agentes_de_libreria_admite_solo_las_restricciones(self):
        self.assertEqual(verificar_sincronia.verificar_frontmatter_agentes(self.raiz), [])
        self.escribir(".agents/skills/impeccable/agents/impeccable-documenter.agent.md",
                      "---\nname: impeccable-documenter\ndescription: Documenta.\neffort: high\n---\n\nX.\n")
        problemas = verificar_sincronia.verificar_frontmatter_agentes(self.raiz)
        self.assertEqual(len(problemas), 1, problemas)
        self.assertIn("effort", problemas[0])

    def test_no_borra_un_skill_ajeno_de_una_libreria_no_elegida(self):
        self.elegir("impeccable")
        self.verificar(regenerar=True)
        self.elegir("frontend-design")
        ajeno = self.raiz / ".claude/skills/impeccable/SKILL.md"
        ajeno.write_text("# Instalación oficial\n", encoding="utf-8")
        problemas = self.verificar(regenerar=True)
        self.assertEqual(ajeno.read_text(encoding="utf-8"), "# Instalación oficial\n")
        self.assertTrue(any(".claude/skills/impeccable/SKILL.md" in p for p in problemas), problemas)

    def test_no_borra_un_agente_ajeno_de_una_libreria_no_elegida(self):
        self.elegir("impeccable")
        self.verificar(regenerar=True)
        self.elegir("frontend-design")
        ajeno = self.raiz / ".claude/agents/impeccable-documenter.md"
        ajeno.write_text("Mío.\n", encoding="utf-8")
        problemas = self.verificar(regenerar=True)
        self.assertEqual(ajeno.read_text(encoding="utf-8"), "Mío.\n")
        self.assertTrue(any(".claude/agents/impeccable-documenter.md" in p for p in problemas), problemas)

    def test_la_descripcion_en_bloque_se_adapta_en_una_sola_linea(self):
        self.escribir(".agents/skills/frontend-design/SKILL.md",
                      "---\nname: frontend-design\ndescription: >-\n  Dirección visual\n  distintiva.\n---\n\n# x\n")
        self.elegir("frontend-design")
        self.verificar(regenerar=True)
        for ruta in (".claude/skills/frontend-design/SKILL.md", ".github/skills/frontend-design/SKILL.md"):
            with self.subTest(ruta):
                texto = self.texto(ruta)
                self.assertIn("\ndescription: Dirección visual distintiva.\n", texto)
                self.assertNotIn("description: >-", texto)

    def test_una_descripcion_con_dos_puntos_se_cita_para_que_el_yaml_sea_valido(self):
        self.escribir(".agents/skills/frontend-design/SKILL.md",
                      "---\nname: frontend-design\ndescription: Sitios como x.ai: texto claro.\n---\n\n# x\n")
        self.elegir("frontend-design")
        self.verificar(regenerar=True)
        self.assertIn('\ndescription: "Sitios como x.ai: texto claro."\n', self.texto(".claude/skills/frontend-design/SKILL.md"))

    def test_una_descripcion_ya_citada_en_la_fuente_no_se_cita_otra_vez(self):
        self.escribir(".agents/skills/frontend-design/SKILL.md",
                      '---\nname: frontend-design\ndescription: "Sitios como x.ai: texto claro."\n---\n\n# x\n')
        self.elegir("frontend-design")
        self.verificar(regenerar=True)
        texto = self.texto(".claude/skills/frontend-design/SKILL.md")
        self.assertIn('\ndescription: "Sitios como x.ai: texto claro."\n', texto)
        self.assertNotIn('\\"', texto)

    def test_una_descripcion_que_empieza_por_almohadilla_o_acaba_en_dos_puntos_se_cita(self):
        self.escribir(".agents/skills/frontend-design/SKILL.md",
                      "---\nname: frontend-design\ndescription: Lista de pasos:\n---\n\n# x\n")
        self.elegir("frontend-design")
        self.verificar(regenerar=True)
        self.assertIn('\ndescription: "Lista de pasos:"\n', self.texto(".claude/skills/frontend-design/SKILL.md"))
        self.escribir(".agents/skills/frontend-design/SKILL.md",
                      '---\nname: frontend-design\ndescription: "# Título"\n---\n\n# x\n')
        self.verificar(regenerar=True)
        self.assertIn('\ndescription: "# Título"\n', self.texto(".claude/skills/frontend-design/SKILL.md"))

    def test_no_sobrescribe_un_skill_ajeno_de_la_libreria_elegida(self):
        self.elegir("frontend-design")
        self.verificar(regenerar=True)
        ajeno = self.raiz / ".claude/skills/frontend-design/SKILL.md"
        ajeno.write_text("# Instalación oficial\n", encoding="utf-8")
        self.escribir(".agents/skills/frontend-design/SKILL.md",
                      "---\nname: frontend-design\ndescription: Otra descripción.\n---\n\n# x\n")
        problemas = self.verificar(regenerar=True)
        self.assertEqual(ajeno.read_text(encoding="utf-8"), "# Instalación oficial\n")
        self.assertTrue(any(".claude/skills/frontend-design/SKILL.md" in p for p in problemas), problemas)

    def test_las_lineas_de_un_bloque_con_dos_puntos_no_son_claves(self):
        self.escribir(".agents/skills/impeccable/agents/impeccable-documenter.agent.md",
                      "---\nname: impeccable-documenter\ndescription: >-\n  Uno.\n  Uso: dos.\n---\n\nX.\n")
        self.assertEqual(verificar_sincronia.verificar_frontmatter_agentes(self.raiz), [])


if __name__ == "__main__":
    unittest.main()
