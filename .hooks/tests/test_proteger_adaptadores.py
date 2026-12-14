"""Pruebas del hook de protección de adaptadores y de la generación de su configuración."""

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
HOOK = RAIZ / ".hooks" / "proteger_adaptadores.py"
sys.path.insert(0, str(RAIZ / ".agents" / "skills" / "mantenimiento-fabrica" / "scripts"))
sys.dont_write_bytecode = True

import verificar_sincronia  # noqa: E402


def ejecutar(entrada) -> subprocess.CompletedProcess:
    texto = entrada if isinstance(entrada, str) else json.dumps(entrada)
    return subprocess.run(
        [sys.executable, str(HOOK)], input=texto.encode("utf-8"), capture_output=True, cwd=tempfile.gettempdir()
    )


def claude(ruta: str, cwd: Path = RAIZ) -> dict:
    return {"cwd": str(cwd), "tool_name": "Edit", "tool_input": {"file_path": ruta}}


class HookTest(unittest.TestCase):
    PROTEGIDAS = (
        ".claude/agents/devops.md",
        ".claude/skills/flujos-git/SKILL.md",
        ".github/agents/devops.agent.md",
        ".github/skills/nuevo/SKILL.md",
    )

    def test_bloquea_las_cuatro_carpetas_con_ruta_absoluta(self):
        for relativa in self.PROTEGIDAS:
            with self.subTest(relativa):
                resultado = ejecutar(claude(str(RAIZ / relativa)))
                self.assertEqual(resultado.returncode, 2)
                self.assertIn("--regenerar", resultado.stderr.decode("utf-8"))

    def test_bloquea_rutas_relativas_con_ambos_separadores_y_puntos(self):
        for ruta in (".claude/agents/a.md", ".github\\skills\\x\\SKILL.md", ".agents/../.claude/agents/a.md"):
            with self.subTest(ruta):
                self.assertEqual(ejecutar(claude(ruta)).returncode, 2)

    def test_resuelve_la_ruta_relativa_contra_cwd(self):
        self.assertEqual(ejecutar(claude("a.md", RAIZ / ".claude" / "agents")).returncode, 2)

    def test_bloquea_la_entrada_de_copilot(self):
        argumentos = {"path": str(RAIZ / ".github/agents/devops.agent.md")}
        for valor in (argumentos, json.dumps(argumentos)):
            with self.subTest(type(valor).__name__):
                resultado = ejecutar({"cwd": str(RAIZ), "toolName": "edit", "toolArgs": valor})
                self.assertEqual(resultado.returncode, 2)

    def test_bloquea_la_ruta_en_filepath(self):
        ruta = str(RAIZ / ".claude/agents/devops.md")
        resultado = ejecutar({"cwd": str(RAIZ), "tool_input": {"filePath": ruta}})
        self.assertEqual(resultado.returncode, 2)

    def test_permite_fuentes_y_otros_archivos(self):
        for ruta in (".agents/devops.agent.md", ".agents/skills/flujos-git/SKILL.md", "README.md", ".claude/settings.json",
                     ".claude/agents-notas.md"):
            with self.subTest(ruta):
                self.assertEqual(ejecutar(claude(ruta)).returncode, 0)

    def test_permite_proyectos_fuera_de_la_fabrica(self):
        otro = Path(tempfile.gettempdir()) / "otro-proyecto"
        self.assertEqual(ejecutar(claude(str(otro / ".claude/agents/a.md"), otro)).returncode, 0)

    def test_permite_entradas_ilegibles_o_sin_ruta(self):
        for entrada in ("", "no es json", "[]", {"tool_input": {}}, {"toolArgs": "x"}):
            with self.subTest(entrada=entrada):
                self.assertEqual(ejecutar(entrada).returncode, 0)


class ConfiguracionTest(unittest.TestCase):
    def setUp(self):
        self.raiz = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.raiz)
        (self.raiz / ".hooks").mkdir()
        for script in HOOK.parent.glob("*.py"):
            shutil.copy(script, self.raiz / ".hooks")
        self.claude = self.raiz / ".claude" / "settings.json"
        self.copilot = self.raiz / ".github" / "hooks" / "proteger-adaptadores.json"
        self.evidencias = self.copilot.with_name("proteger-evidencias.json")
        self.sincronia = self.copilot.with_name("comprobar-sincronia.json")
        self.contexto = self.copilot.with_name("cargar-contexto.json")

    def verificar(self, regenerar: bool = False) -> list[str]:
        with contextlib.redirect_stdout(io.StringIO()):
            return verificar_sincronia.verificar_hooks(self.raiz, regenerar)

    def test_informa_configuraciones_ausentes_y_las_genera(self):
        self.assertEqual(len(self.verificar()), 8)
        self.assertEqual(self.verificar(regenerar=True), [])
        self.assertEqual(self.verificar(), [])
        self.assertIn("Edit|Write", self.claude.read_text(encoding="utf-8"))
        self.assertIn("preToolUse", self.copilot.read_text(encoding="utf-8"))
        self.assertIn("proteger_evidencias.py", self.claude.read_text(encoding="utf-8"))
        self.assertIn("proteger_evidencias.py", self.evidencias.read_text(encoding="utf-8"))

    def test_genera_la_comprobacion_de_sincronia_posterior_a_editar(self):
        self.verificar(regenerar=True)
        hooks = json.loads(self.claude.read_text(encoding="utf-8"))["hooks"]
        self.assertIn("PostToolUse", hooks)
        [posterior] = hooks["PostToolUse"]
        self.assertEqual(posterior["matcher"], "Edit|Write")
        sincronia, proyectos = [h["command"] for h in posterior["hooks"]]
        self.assertIn("comprobar_sincronia.py", sincronia)
        self.assertIn("validar_proyectos.py", proyectos)
        previos = [h["command"] for entrada in hooks["PreToolUse"] for h in entrada["hooks"]]
        self.assertEqual(len(previos), 4)
        self.assertIn("proteger_adaptadores.py", previos[0])
        self.assertIn("proteger_evidencias.py", previos[1])
        self.assertIn("limitar_por_rol.py", previos[2])
        self.assertIn("compuerta_delegacion.py", previos[3])
        copilot = json.loads(self.sincronia.read_text(encoding="utf-8"))["hooks"]
        self.assertEqual(list(copilot), ["postToolUse"])
        [entrada] = copilot["postToolUse"]
        self.assertEqual(entrada["matcher"], "edit|create|apply_patch")
        for shell in ("bash", "powershell"):
            self.assertIn(".hooks/comprobar_sincronia.py", entrada[shell])
        for previo in (self.copilot, self.evidencias):
            self.assertEqual(list(json.loads(previo.read_text(encoding="utf-8"))["hooks"]), ["preToolUse"])

    def test_genera_la_carga_de_contexto_al_iniciar_sesion_sin_matcher(self):
        self.verificar(regenerar=True)
        hooks = json.loads(self.claude.read_text(encoding="utf-8"))["hooks"]
        self.assertIn("SessionStart", hooks)
        [inicio] = hooks["SessionStart"]
        self.assertEqual(list(inicio), ["hooks"])
        [comando] = [h["command"] for h in inicio["hooks"]]
        self.assertIn("cargar_contexto.py", comando)
        copilot = json.loads(self.contexto.read_text(encoding="utf-8"))["hooks"]
        self.assertEqual(list(copilot), ["sessionStart"])
        [entrada] = copilot["sessionStart"]
        self.assertNotIn("matcher", entrada)
        for shell in ("bash", "powershell"):
            self.assertIn(".hooks/cargar_contexto.py", entrada[shell])

    def test_detecta_y_repara_una_configuracion_alterada(self):
        self.verificar(regenerar=True)
        self.copilot.write_text("{}", encoding="utf-8")
        self.assertEqual(len(self.verificar()), 1)
        self.verificar(regenerar=True)
        self.assertEqual(self.verificar(), [])

    def test_conserva_las_demas_claves_de_claude(self):
        self.claude.parent.mkdir()
        self.claude.write_text('{"permissions": {"allow": ["Read"]}}', encoding="utf-8")
        self.verificar(regenerar=True)
        datos = json.loads(self.claude.read_text(encoding="utf-8"))
        self.assertEqual(datos["permissions"], {"allow": ["Read"]})
        self.assertIn("hooks", datos)

    def test_no_sobrescribe_un_json_invalido(self):
        self.claude.parent.mkdir()
        self.claude.write_text("{roto", encoding="utf-8")
        self.assertEqual(len(self.verificar(regenerar=True)), 1)
        self.assertEqual(self.claude.read_text(encoding="utf-8"), "{roto")

    def test_no_genera_configuracion_si_falta_un_script(self):
        for nombre in ("comun.py", "proteger_adaptadores.py", "proteger_evidencias.py", "comprobar_sincronia.py",
                       "validar_proyectos.py", "cargar_contexto.py", "limitar_por_rol.py",
                       "compuerta_delegacion.py"):
            with self.subTest(nombre):
                script = self.raiz / ".hooks" / nombre
                contenido = script.read_bytes() if script.exists() else b""
                script.unlink(missing_ok=True)
                self.assertEqual(len(self.verificar(regenerar=True)), 1)
                self.assertFalse(self.claude.exists())
                script.write_bytes(contenido)


class ComandoClaudeTest(unittest.TestCase):
    """Copilot también ejecuta `.claude/settings.json`: en PowerShell y quizá sin CLAUDE_PROJECT_DIR."""

    SHELLS = [s for s in ("powershell", "pwsh", "bash") if shutil.which(s) and (s != "bash" or os.name != "nt")]

    def ejecutar_comandos(self, ruta: str, cwd: Path, entorno: dict) -> dict:
        grupos = [g for evento in verificar_sincronia.HOOKS_CLAUDE.values() for g in evento]
        comandos = [h["command"] for g in grupos for h in g["hooks"]]
        codigos = {}
        for shell in self.SHELLS:
            for comando in comandos:
                bandera, final = ("-c", "") if shell == "bash" else ("-Command", "; exit $LASTEXITCODE")
                codigos[shell, comando] = subprocess.run(
                    [shell, "-NoProfile", bandera, comando + final] if bandera == "-Command" else [shell, bandera, comando],
                    input=json.dumps(claude(ruta)).encode("utf-8"), capture_output=True, cwd=cwd, env=entorno,
                ).returncode
        return codigos

    def entorno(self, **extra) -> dict:
        return {**{k: v for k, v in os.environ.items() if k not in ("CLAUDE_PROJECT_DIR", "FACTORY_ROL")}, **extra}

    def test_sin_la_variable_no_bloquea_una_edicion_normal(self):
        codigos = self.ejecutar_comandos("AGENTS.md", RAIZ, self.entorno())
        self.assertEqual(set(codigos.values()), {0}, codigos)

    def test_con_la_variable_protege_desde_cualquier_directorio(self):
        codigos = self.ejecutar_comandos(
            ".claude/agents/devops.md", Path(tempfile.gettempdir()), self.entorno(CLAUDE_PROJECT_DIR=str(RAIZ))
        )
        bloqueos = {clave: c for clave, c in codigos.items() if "proteger_adaptadores" in clave[1]}
        self.assertEqual(set(bloqueos.values()), {2}, codigos)

    def test_con_la_variable_carga_el_contexto_desde_cualquier_directorio(self):
        grupos = verificar_sincronia.HOOKS_CLAUDE.get("SessionStart", [])
        comandos = [h["command"] for g in grupos for h in g["hooks"]]
        self.assertEqual(len(comandos), 1, "falta el hook de SessionStart")
        for shell in self.SHELLS:
            with self.subTest(shell):
                resultado = subprocess.run(
                    [shell, "-NoProfile", "-Command" if shell != "bash" else "-c", comandos[0]],
                    input=b"{}", capture_output=True, cwd=tempfile.gettempdir(),
                    env=self.entorno(CLAUDE_PROJECT_DIR=str(RAIZ)),
                )
                self.assertEqual(resultado.returncode, 0)
                self.assertIn(b"herdr.enabled=", resultado.stdout)


if __name__ == "__main__":
    unittest.main()
