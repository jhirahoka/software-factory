"""Pruebas de `medir_coste.py` con registros inventados de Claude Code y Copilot."""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import medir_coste  # noqa: E402


def escribir(ruta: Path, *eventos) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    lineas = [e if isinstance(e, str) else json.dumps(e) for e in eventos]
    ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def mensaje(ident: str, salida: int = 10, modelo: str = "sonnet") -> dict:
    uso = {
        "input_tokens": 1,
        "cache_read_input_tokens": 100,
        "cache_creation_input_tokens": 20,
        "output_tokens": salida,
    }
    return {"type": "assistant", "message": {"id": ident, "model": modelo, "usage": uso}}


def llamada(ident: str, nano: int = 1, agente: str = None) -> dict:
    uso = {
        "accounting": {"sourceSessionId": "s", "usageId": ident},
        "model": "gpt",
        "inputTokens": 121,
        "cacheReadTokens": 100,
        "cacheWriteTokens": 20,
        "outputTokens": 10,
        "copilotUsage": {"totalNanoAiu": nano},
    }
    evento = {"type": "session.usage_record", "data": {"usage": uso}}
    return {**evento, "agentId": agente} if agente else evento


class Base(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        base = Path(temporal.name)
        self.raiz = base / "mi repo"
        self.claude = base / "claude"
        self.copilot = base / "copilot"
        self.proyecto = self.claude / medir_coste.slug_claude(self.raiz)

    def inicio(self, cwd: Path = None) -> dict:
        return {"type": "session.start", "data": {"context": {"cwd": str(cwd or self.raiz)}}}

    def sesion_copilot(self, nombre: str, *eventos) -> None:
        escribir(self.copilot / nombre / "events.jsonl", *eventos)


class PruebasClaude(Base):
    def leer(self):
        return medir_coste.leer_claude(self.claude, self.raiz)

    def test_slug_sustituye_lo_no_alfanumerico(self):
        self.assertEqual(medir_coste.slug_claude(Path("a b.c")), "a-b-c")

    def test_cuenta_cada_mensaje_una_vez_con_su_ultimo_uso(self):
        escribir(self.proyecto / "s1.jsonl", mensaje("m1", 3), mensaje("m1", 10), "no es json")
        [registro] = self.leer()
        self.assertEqual(registro.agente, medir_coste.PRINCIPAL)
        self.assertEqual(
            (registro.entrada, registro.cache_lectura, registro.cache_escritura, registro.salida),
            (1, 100, 20, 10),
        )

    def test_el_subagente_toma_su_rol_y_no_repite_mensajes_heredados(self):
        escribir(self.proyecto / "s1.jsonl", mensaje("m1"))
        hijo = self.proyecto / "s1" / "subagents" / "agent-1.jsonl"
        escribir(hijo, mensaje("m1"), mensaje("m2"))
        hijo.with_suffix(".meta.json").write_text('{"agentType": "qa"}', encoding="utf-8")
        agentes = sorted(r.agente for r in self.leer())
        self.assertEqual(agentes, sorted([medir_coste.PRINCIPAL, "qa"]))

    def test_la_sesion_con_agente_elegido_lleva_su_rol(self):
        ajuste = {"type": "agent-setting", "agentSetting": "revisor"}
        escribir(self.proyecto / "s1.jsonl", ajuste, mensaje("m1"))
        self.assertEqual(self.leer()[0].agente, "revisor")

    def test_ignora_mensajes_sinteticos(self):
        escribir(self.proyecto / "s1.jsonl", mensaje("m1", modelo="<synthetic>"))
        self.assertEqual(self.leer(), [])


class PruebasCopilot(Base):
    def leer(self):
        return medir_coste.leer_copilot(self.copilot, self.raiz)

    def test_suma_cada_llamada_aunque_la_sesion_no_se_haya_cerrado(self):
        self.sesion_copilot("s1", self.inicio(), llamada("a"), llamada("b"))
        registros = self.leer()
        self.assertEqual(len(registros), 2)
        r = registros[0]
        self.assertEqual((r.entrada, r.cache_lectura, r.cache_escritura, r.salida), (1, 100, 20, 10))

    def test_no_repite_llamadas_copiadas_a_otra_sesion(self):
        self.sesion_copilot("s1", self.inicio(), llamada("a"))
        self.sesion_copilot("s2", self.inicio(), llamada("a"))
        self.assertEqual(len(self.leer()), 1)

    def test_atribuye_a_cada_llamada_el_rol_vigente_o_el_del_subagente(self):
        elegido = {"type": "subagent.selected", "data": {"agentName": "devops"}}
        quitado = {"type": "subagent.deselected", "data": {}}
        delegado = {"type": "subagent.started", "data": {"agentName": "qa"}, "agentId": "x"}
        self.sesion_copilot(
            "s1",
            self.inicio(),
            elegido,
            llamada("a"),
            delegado,
            llamada("b", agente="x"),
            quitado,
            llamada("c"),
        )
        self.assertEqual([r.agente for r in self.leer()], ["devops", "qa", medir_coste.PRINCIPAL])

    def test_solo_incluye_sesiones_de_la_raiz_o_sus_subcarpetas(self):
        self.sesion_copilot("s1", self.inicio(self.raiz / "sub"), llamada("a", 1))
        ajena = self.raiz.with_name("mi repo 2")
        self.sesion_copilot("s2", self.inicio(ajena), llamada("b", 9))
        self.assertEqual([r.nano_aiu for r in self.leer()], [1])


class PruebasFechas(Base):
    def test_limita_ambas_cli_al_intervalo_incluidos_los_extremos(self):
        dias = ("2026-01-01", "2026-01-02", "2026-01-03")
        fechado = lambda evento, dia: {**evento, "timestamp": f"{dia}T23:00:00Z"}
        escribir(self.proyecto / "s1.jsonl", *(fechado(mensaje(d), d) for d in dias))
        self.sesion_copilot("s1", self.inicio(), *(fechado(llamada(d), d) for d in dias))
        intervalo = ("2026-01-02", "2026-01-02")
        self.assertEqual(len(medir_coste.leer_claude(self.claude, self.raiz, intervalo)), 1)
        self.assertEqual(len(medir_coste.leer_copilot(self.copilot, self.raiz, intervalo)), 1)


class PruebasInforme(Base):
    def test_agrupa_por_agente_con_fase_y_sin_mezclar_unidades(self):
        escribir(self.proyecto / "s1.jsonl", mensaje("m1"))
        escribir(self.proyecto / "s2.jsonl", mensaje("m2"))
        delegado = {"type": "subagent.started", "data": {"agentName": "qa"}, "agentId": "x"}
        self.sesion_copilot("s1", self.inicio(), delegado, llamada("a", 2_500_000_000, "x"))
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            medir_coste.main(
                ["--raiz", str(self.raiz), "--claude", str(self.claude), "--copilot", str(self.copilot)]
            )
        texto = salida.getvalue()
        self.assertIn("| sesión principal | — | sonnet | 2 | 200 | 40 | 20 | 100.0 % |", texto)
        self.assertIn("| qa | 9 | gpt | 1 | 100 | 20 | 10 | 2.50 | 100.0 % |", texto)

    def test_avisa_si_no_hay_datos(self):
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            medir_coste.main(
                ["--raiz", str(self.raiz), "--claude", str(self.claude), "--copilot", str(self.copilot)]
            )
        self.assertEqual(salida.getvalue().count("Sin datos."), 2)


class PruebasReporte(Base):
    def setUp(self):
        super().setUp()
        self.requisito = self.raiz / ".specs" / "demo" / "001-algo"
        self.requisito.mkdir(parents=True)
        (self.requisito / "spec.md").write_text("# spec", encoding="utf-8")
        self.informe = self.requisito / "evidencias" / "coste.md"
        escribir(self.proyecto / "s1.jsonl", mensaje("m1"))
        delegado = {"type": "subagent.started", "data": {"agentName": "qa"}, "agentId": "x"}
        self.sesion_copilot("s1", self.inicio(), delegado, llamada("a", 2_500_000_000, "x"))

    def reportar(self, plan=1000, carpeta: Path = None) -> str:
        salida = io.StringIO()
        with mock.patch.object(medir_coste, "plan_aic", return_value=plan):
            with contextlib.redirect_stdout(salida):
                medir_coste.main(
                    ["--raiz", str(self.raiz), "--claude", str(self.claude)]
                    + ["--copilot", str(self.copilot), "--reporte", str(carpeta or self.requisito)]
                )
        return salida.getvalue()

    def test_crea_la_evidencia_con_aic_plan_y_tokens_de_claude(self):
        self.reportar()
        texto = self.informe.read_text(encoding="utf-8")
        self.assertIn("**1000 AIC**", texto)
        self.assertIn("| qa | 2.50 | 0.25 % | gpt |", texto)
        self.assertIn("| **Total** | **2.50** | **0.25 %** | — |", texto)
        self.assertIn("| sesión principal | — | sonnet | 1 | 100 | 20 | 10 | 100.0 % |", texto)
        self.assertNotRegex(texto, r"\{\w+\}")

    def test_should_warn_about_other_projects_consumption_when_the_report_is_created(self):
        self.reportar()
        self.assertIn("pueden incluir consumo de otros proyectos", self.informe.read_text(encoding="utf-8"))

    def test_sin_plan_deja_los_porcentajes_en_blanco(self):
        self.reportar(plan=None)
        texto = self.informe.read_text(encoding="utf-8")
        self.assertIn("| qa | 2.50 | — | gpt |", texto)
        self.assertIn("**no disponible**", texto)

    def test_no_sobrescribe_un_informe_existente(self):
        self.informe.parent.mkdir()
        self.informe.write_text("previo", encoding="utf-8")
        self.assertIn("Ya existe", self.reportar())
        self.assertEqual(self.informe.read_text(encoding="utf-8"), "previo")

    def test_rechaza_una_carpeta_sin_spec(self):
        with self.assertRaises(SystemExit):
            self.reportar(carpeta=self.raiz)
        self.assertFalse((self.raiz / "evidencias").exists())


class PruebasPlan(unittest.TestCase):
    def plan(self, **efecto):
        with mock.patch.object(medir_coste.subprocess, "run", **efecto):
            return medir_coste.plan_aic()

    def test_lee_la_cuota_del_plan(self):
        cuota = {"quota_snapshots": {"premium_interactions": {"entitlement": 1500}}}
        respuesta = mock.Mock(stdout=json.dumps(cuota))
        self.assertEqual(self.plan(return_value=respuesta), 1500)

    def test_devuelve_none_si_no_se_puede_consultar(self):
        fallos = (FileNotFoundError(), medir_coste.subprocess.TimeoutExpired("gh", 1))
        for fallo in fallos:
            self.assertIsNone(self.plan(side_effect=fallo))
        for texto in ("no es json", "{}", "[]"):
            self.assertIsNone(self.plan(return_value=mock.Mock(stdout=texto)))


class PruebasFases(unittest.TestCase):
    def test_agrupa_enteros_consecutivos_en_rangos(self):
        for fases, esperado in (([1, 2, 3], "1-3"), ([4], "4"), ([8, 11], "8, 11"), ([10, 11], "10-11")):
            with self.subTest(fases=fases):
                self.assertEqual(medir_coste.formatear_fases(fases), esperado)

    def test_construye_las_fases_de_cada_rol_desde_el_catalogo(self):
        esperado = {
            "analista-requisitos": "1-3",
            "disenador-ui-ux": "4",
            "arquitecto": "4-6",
            "pruebas-unitarias": "7",
            "desarrollador-angular": "8",
            "documentador-codigo": "8, 11",
            "documentador": "8",
            "qa": "9",
            "revisor": "9",
            "devops": "10-11",
        }
        self.assertEqual(medir_coste.FASES, esperado)

    def test_termina_con_mensaje_claro_si_roles_json_falta_o_es_invalido(self):
        for texto in (None, "no es json", "[]", '{"roles": []}', '{"roles": {"qa": {"desactivable": true}}}'):
            with self.subTest(texto=texto), tempfile.TemporaryDirectory() as carpeta:
                raiz = Path(carpeta)
                if texto is not None:
                    (raiz / "roles.json").write_text(texto, encoding="utf-8")
                with self.assertRaises(SystemExit) as error:
                    medir_coste.fases_de_catalogo(raiz)
                self.assertIn("roles.json", str(error.exception))

    def test_fases_de_catalogo_excluye_al_orquestador(self):
        with tempfile.TemporaryDirectory() as carpeta:
            catalogo = {"roles": {"orquestador": {"fases": [1, 2], "desactivable": False},
                                  "qa": {"fases": [9], "desactivable": True}}}
            (Path(carpeta) / "roles.json").write_text(json.dumps(catalogo), encoding="utf-8")
            self.assertEqual(medir_coste.fases_de_catalogo(Path(carpeta)), {"qa": "9"})


if __name__ == "__main__":
    unittest.main()
