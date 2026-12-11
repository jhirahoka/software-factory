"""Código común de los hooks: lectura de la entrada (Claude Code o Copilot), rutas y bloqueo."""

import json
import os
import re
import sys
from collections.abc import Callable
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
# Admite espacios previos y el envoltorio heredoc (`<<'EOF'`).
INICIO_PARCHE = re.compile(r"""\s*(?:<<-?['"]?\w+['"]?\s+)?\*\*\* Begin Patch""")
CABECERA_PARCHE = re.compile(r"\*\*\* (Add File|Update File|Delete File|Move to): (.+)")
# Argumento de shell, con o sin comillas.
VALOR = r"""(?:"[^"]*"|'[^']*'|[^\s;&|]+)"""
# Solo en posición de comando, para no bloquear búsquedas o textos que citan un comando.
INICIO = r"(?:^|[;&|({`])[ \t]*(?:(?:sudo|time|then|do|else|xargs)[ \t]+|\w+=[^\s;&|]*[ \t]+)*"


def normalizar(ruta: str) -> str:
    return os.path.normcase(os.path.realpath(ruta))


def roles_de_fabrica(raiz: Path) -> frozenset[str]:
    """Nombres de los roles definidos en `raiz/.agents/*.agent.md`, sin el sufijo `.agent.md`."""
    return frozenset(a.name.removesuffix(".agent.md") for a in (raiz / ".agents").glob("*.agent.md"))


def roles_desactivados(raiz: Path) -> tuple[frozenset[str] | None, str | None]:
    """Roles con `false` en el bloque `roles` de `raiz/settings.json`.

    Devuelve `(desactivados, None)` si la configuración es válida y `(None, motivo)` si no lo es.
    """
    try:
        ajustes = json.loads((raiz / "settings.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        ajustes = None
    if not isinstance(ajustes, dict):
        return None, "settings.json no se puede leer o no es un objeto JSON"
    if "ux-designer" in ajustes:
        return None, "`ux-designer` ya no se admite: usa `roles.disenador-ui-ux`"
    roles = ajustes.get("roles", {})
    if not isinstance(roles, dict):
        return None, "`roles` debe ser un objeto"
    if "orquestador" in roles:
        return None, "`roles.orquestador` no se admite: el orquestador no se desactiva"
    existentes = roles_de_fabrica(raiz)
    for rol in roles:
        if rol not in existentes:
            return None, f"`roles.{rol}`: ese rol no existe en .agents/"
    for rol, activo in roles.items():
        if not isinstance(activo, bool):
            return None, f"`roles.{rol}` debe ser true o false"
    return frozenset(rol for rol, activo in roles.items() if not activo), None


def rutas_de_parche(parche: str) -> list[str]:
    """Rutas de las cabeceras. Dentro de un `Update File`, una línea sangrada es contexto."""
    rutas, actualizando = [], False
    for linea in parche.splitlines():
        cabecera = CABECERA_PARCHE.match(linea if actualizando else linea.lstrip())
        if cabecera:
            tipo, ruta = cabecera.groups()
            rutas.append(ruta)
            actualizando = tipo in ("Update File", "Move to")
    return rutas


def rutas_de(datos: dict) -> list[str]:
    """Rutas que toca la edición: la del argumento o todas las de un `apply_patch`."""
    argumentos = datos.get("tool_input") or datos.get("toolArgs")
    if isinstance(argumentos, str) and not INICIO_PARCHE.match(argumentos):
        argumentos = json.loads(argumentos)
    if isinstance(argumentos, str):
        argumentos = {"patch": argumentos}
    if not isinstance(argumentos, dict):
        return []
    ruta = argumentos.get("file_path") or argumentos.get("filePath") or argumentos.get("path")
    if isinstance(ruta, str) and ruta:
        # Una escritura normal: su contenido no se interpreta aunque parezca un parche.
        rutas = [ruta]
    else:
        parches = (v for v in argumentos.values() if isinstance(v, str) and INICIO_PARCHE.match(v))
        rutas = [r for parche in parches for r in rutas_de_parche(parche)]
    cwd = datos.get("cwd") or os.getcwd()
    return [os.path.join(cwd, r.strip().replace("\\", "/")) for r in rutas]


def leer_entrada() -> tuple[dict, list[str]]:
    """Devuelve la entrada del hook y sus rutas, ambas vacías si es ilegible."""
    try:
        datos = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        if isinstance(datos, dict):
            return datos, rutas_de(datos)
    except ValueError:
        pass
    return {}, []


def bloquear_si(esta_protegida: Callable[[str], bool], motivo: str) -> int:
    """Devuelve 2, con el motivo en stderr, si alguna ruta de la entrada está protegida.

    En cualquier otro caso, incluida una entrada ilegible, devuelve 0.
    """
    _, rutas = leer_entrada()
    if not any(map(esta_protegida, rutas)):
        return 0
    sys.stderr.reconfigure(encoding="utf-8")
    print(motivo, file=sys.stderr)
    return 2


def avisar(datos: dict, informe: str) -> int:
    """Entrega un informe posterior a editar en el formato de cada plataforma.

    Copilot: `additionalContext` en stdout y código 0. Claude Code: stderr y código 2.
    """
    if "toolArgs" in datos:
        sys.stdout.reconfigure(encoding="utf-8")
        print(json.dumps({"additionalContext": informe}, ensure_ascii=False))
        return 0
    sys.stderr.reconfigure(encoding="utf-8")
    print(informe, file=sys.stderr)
    return 2
