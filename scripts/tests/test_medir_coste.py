"""Pruebas de `medir_coste.py` con registros inventados de Claude Code y Copilot."""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
