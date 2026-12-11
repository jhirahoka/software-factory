"""Hook previo a usar una herramienta: limita las escrituras según el rol del agente.

Solo `devops` ejecuta escrituras Git y `revisor` no edita archivos. El rol llega en la entrada
o, en las pestañas de Copilot, en `FACTORY_ROL`. La sesión principal sin rol y los
agentes ajenos a `.agents/` no se restringen. Sale con código 2 para bloquear y con 0 en otro caso.
Solo reconoce los comandos de la lista; no detecta otras escrituras por shell ni alias.
"""

import json
import os
import re
import sys

sys.dont_write_bytecode = True

from comun import RAIZ, leer_entrada  # noqa: E402

EDICION = {"edit", "write", "notebookedit", "create", "apply_patch"}
SHELL = {"bash", "powershell"}
VALOR = r"""(?:"[^"]*"|'[^']*'|[^\s;&|]+)"""
# Solo en posición de comando, para no bloquear búsquedas o textos que citan un comando.
INICIO = r"(?:^|[;&|({`])[ \t]*(?:(?:sudo|time|then|do|else|xargs)[ \t]+|\w+=[^\s;&|]*[ \t]+)*"
# `git`, con o sin ruta y extensión; la ruta puede ir entre comillas.
GIT = r"""(?:["'][^"'\n]*[\\/]git(?:\.exe)?["']|(?:[^\s"';&|]*[\\/])?git(?:\.exe)?)"""
OPCIONES = rf"(?:[ \t]+(?:(?:-[Cc]|--git-dir|--work-tree|--namespace)[ \t]+{VALOR}|--?[\w-]+(?:={VALOR})?))*"
SUBCOMANDOS = (
    r"(?:add|am|commit|push|pull|merge|rebase|reset|restore|checkout|switch|cherry-pick|revert|clean|rm|mv"
    r"|update-ref"
    r"|apply(?![ \t]+--(?:check|stat|numstat|summary)\b)"
    r"|stash(?![ \t]+(?:list|show)\b)"
    r"|worktree[ \t]+(?:add|remove|move|prune)"
    # `tag` a secas o con opciones de consulta es una lectura.
    r"|tag(?![ \t]*(?:$|[;&|)]|\d?>|-(?:l|n\d*|v)\b"
    r"|--(?:list|contains|no-contains|points-at|sort|merged|no-merged|column|verify)\b))"
    r"|branch[ \t]+(?:-[dDmMcCf]|--(?:delete|move|copy|force)))"
)
ESCRITURA = re.compile(
    rf"{INICIO}(?:{GIT}{OPCIONES}[ \t]+{SUBCOMANDOS}|gh[ \t]+pr[ \t]+(?:create|merge))(?![\w-])",
    re.MULTILINE,
)


def motivo_de_bloqueo(datos: dict) -> str | None:
    rol = datos.get("agent_type") or datos.get("agentType") or os.environ.get("FACTORY_ROL")
    roles = {p.name.removesuffix(".agent.md") for p in (RAIZ / ".agents").glob("*.agent.md")}
    if rol not in roles - {"devops"}:
        return None
    herramienta = str(datos.get("tool_name") or datos.get("toolName") or "").lower()
    if rol == "revisor" and herramienta in EDICION:
        return "Bloqueado: revisor trabaja en solo lectura. Comunica los hallazgos al llamador."
    if herramienta not in SHELL:
        return None
    argumentos = datos.get("tool_input") or datos.get("toolArgs")
    if isinstance(argumentos, str):
        argumentos = json.loads(argumentos)
    comando = argumentos.get("command") if isinstance(argumentos, dict) else None
    if isinstance(comando, str) and ESCRITURA.search(comando):
        return f"Bloqueado: {rol} no ejecuta escrituras Git. Delégalas en devops."
    return None


def main() -> int:
    datos, _ = leer_entrada()
    motivo = motivo_de_bloqueo(datos)
    if not motivo:
        return 0
    sys.stderr.reconfigure(encoding="utf-8")
    print(motivo, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
