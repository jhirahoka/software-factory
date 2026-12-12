"""Pruebas del hook que limita las herramientas por rol, sobre una copia temporal de la fábrica."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1]
ROLES = ("devops", "revisor", "qa", "orquestador")
ESCRITURAS = (
    "git add .", "git commit -m x", "git push origin main", "git pull", "git merge main", "git rebase main",
    "git reset --hard", "git restore a.txt", "git checkout main", "git switch main", "git stash",
    "git stash pop", "git tag v1", "git tag -d v1", "git cherry-pick abc", "git revert abc", "git clean -fd",
    "git rm a.txt", "git mv a b", "git branch -D x", 'git -C "C:/un repo" commit -m x',
    "git -c user.name=x --no-pager commit", "git status && git commit -m x", "git status; git push",
    "/usr/bin/git commit", '& "C:/Git/bin/git.exe" push', "gh pr create --fill", "gh pr merge 1",
    "git branch --delete x", "git branch -f main HEAD", "git branch --move a b", "git am x.patch",
    "git apply x.patch", "git worktree add ../x", "git worktree remove x", "git update-ref HEAD abc",
    "git --git-dir .git commit", "git --work-tree . add .", "cd repo\ngit push", "(git commit -m x)",
    "GIT_EDITOR=true git rebase main", '"C:/Program Files/Git/bin/git.exe" push',
)
LECTURAS = (
    "git status --short", "git log --oneline", "git log --grep commit", "git diff main", "git show HEAD",
    "git branch --show-current", "git stash list", "git stash show", "git tag", "git tag -l",
    "git config --get user.name", "gh pr view 1", "python -m unittest", "ls .git/hooks", "digit add",
    "git tag --contains HEAD", "git tag --points-at HEAD", "git tag --sort=-creatordate", "git tag -n",
    "git tag -v v1", "git tag 2>/dev/null", "git apply --check x.patch", "git worktree list",
    'grep -rn "git commit" README.md', "rg 'git push' .agents/skills", 'echo "no hagas git add"',
)


class LimitarPorRolTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raiz = Path(tempfile.mkdtemp())
        cls.addClassCleanup(shutil.rmtree, cls.raiz)
        (cls.raiz / ".hooks").mkdir()
        for script in HOOKS.glob("*.py"):
            shutil.copy(script, cls.raiz / ".hooks")
        (cls.raiz / ".agents").mkdir()
        for rol in ROLES:
            (cls.raiz / ".agents" / f"{rol}.agent.md").write_text("x", encoding="utf-8")

    def ejecutar(self, entrada, rol_de_pestana: str | None = None) -> subprocess.CompletedProcess:
        # Sin heredar el rol de la pestaña desde la que se ejecuten las pruebas.
        entorno = {c: v for c, v in os.environ.items() if c != "FACTORY_ROL"}
        if rol_de_pestana:
            entorno["FACTORY_ROL"] = rol_de_pestana
        texto = entrada if isinstance(entrada, str) else json.dumps(entrada)
        return subprocess.run(
            [sys.executable, str(self.raiz / ".hooks" / "limitar_por_rol.py")],
            input=texto.encode("utf-8"), capture_output=True, cwd=tempfile.gettempdir(), env=entorno,
        )

    def shell(self, rol: str | None, comando: str, herramienta: str = "Bash") -> int:
        entrada = {"tool_name": herramienta, "tool_input": {"command": comando}}
        if rol:
            entrada["agent_type"] = rol
        return self.ejecutar(entrada).returncode

    def test_bloquea_las_escrituras_git_de_un_rol_distinto_de_devops_y_orquestador(self):
        for comando in ESCRITURAS:
            with self.subTest(comando):
                self.assertEqual(self.shell("qa", comando), 2)

    def test_permite_las_lecturas_y_otros_comandos(self):
        for comando in LECTURAS:
            with self.subTest(comando):
                self.assertEqual(self.shell("qa", comando), 0)

    def test_bloquea_en_powershell_y_explica_el_motivo(self):
        resultado = self.ejecutar(
            {"agent_type": "qa", "tool_name": "PowerShell", "tool_input": {"command": "git push"}}
        )
        self.assertEqual(resultado.returncode, 2)
        self.assertIn("devops", resultado.stderr.decode("utf-8"))

    def test_permite_a_devops_el_orquestador_la_sesion_principal_y_los_agentes_genericos(self):
        for rol in ("devops", "orquestador", None, "claude", "general-purpose", "fork"):
            with self.subTest(rol):
                self.assertEqual(self.shell(rol, "git commit -m x"), 0)

    def test_bloquea_las_ediciones_del_revisor(self):
        for herramienta in ("Edit", "Write", "NotebookEdit"):
            with self.subTest(herramienta):
                entrada = {"agent_type": "revisor", "tool_name": herramienta, "tool_input": {"file_path": "a.md"}}
                resultado = self.ejecutar(entrada)
                self.assertEqual(resultado.returncode, 2)
                self.assertIn("solo lectura", resultado.stderr.decode("utf-8"))

    def test_permite_al_orquestador_en_powershell_copilot_y_pestana(self):
        self.assertEqual(self.shell("orquestador", "git push", "PowerShell"), 0)
        copilot = {"agentType": "orquestador", "toolName": "powershell", "toolArgs": {"command": "git push"}}
        self.assertEqual(self.ejecutar(copilot).returncode, 0)
        pestana = {"toolName": "powershell", "toolArgs": {"command": "git push"}}
        self.assertEqual(self.ejecutar(pestana, "orquestador").returncode, 0)

    def test_permite_las_ediciones_de_otros_roles(self):
        for rol in ("qa", "devops", None):
            with self.subTest(rol):
                entrada = {"agent_type": rol, "tool_name": "Write", "tool_input": {"file_path": "a.md"}}
                self.assertEqual(self.ejecutar(entrada).returncode, 0)

    def test_bloquea_la_entrada_de_copilot(self):
        casos = (
            ("powershell", {"command": "git commit --dry-run"}),
            ("bash", json.dumps({"command": "git push"})),
            ("edit", {"path": "a.md"}),
            ("create", {"path": "a.md"}),
            ("apply_patch", "*** Begin Patch\n*** Add File: a.md\n+x\n*** End Patch"),
        )
        for herramienta, argumentos in casos:
            with self.subTest(herramienta):
                entrada = {"agentType": "revisor", "toolName": herramienta, "toolArgs": argumentos}
                self.assertEqual(self.ejecutar(entrada).returncode, 2)

    def test_permite_las_lecturas_de_copilot(self):
        for herramienta, argumentos in (("view", {"path": "a.md"}), ("powershell", {"command": "git status"})):
            with self.subTest(herramienta):
                entrada = {"agentType": "revisor", "toolName": herramienta, "toolArgs": argumentos}
                self.assertEqual(self.ejecutar(entrada).returncode, 0)

    def test_limita_la_pestana_de_copilot_por_su_variable_de_entorno(self):
        escritura = {"toolName": "powershell", "toolArgs": {"command": "git add ."}}
        edicion = {"toolName": "edit", "toolArgs": {"path": "a.md"}}
        self.assertEqual(self.ejecutar(escritura, "qa").returncode, 2)
        self.assertEqual(self.ejecutar(edicion, "revisor").returncode, 2)
        for rol in ("devops", "inventado"):
            with self.subTest(rol=rol):
                self.assertEqual(self.ejecutar(escritura, rol).returncode, 0)

    def test_el_rol_de_la_entrada_prevalece_sobre_el_de_la_pestana(self):
        for rol_de_pestana, rol, codigo in (("qa", "devops", 0), ("devops", "qa", 2)):
            with self.subTest(pestana=rol_de_pestana, rol=rol):
                entrada = {"agentType": rol, "toolName": "bash", "toolArgs": {"command": "git push"}}
                self.assertEqual(self.ejecutar(entrada, rol_de_pestana).returncode, codigo)

    def test_permite_entradas_ilegibles_o_sin_comando(self):
        for entrada in ("", "no es json", "[]", {"agent_type": "qa"}, {"agentType": "qa", "toolArgs": "x"},
                        {"agent_type": "qa", "tool_name": "Bash", "tool_input": {}}):
            with self.subTest(entrada=entrada):
                self.assertEqual(self.ejecutar(entrada).returncode, 0)


if __name__ == "__main__":
    unittest.main()
