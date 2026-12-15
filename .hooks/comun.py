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


def rol_de(datos: dict) -> str | None:
    """Rol del agente: el de la entrada (subagente) o, en una pestaña, el de `FACTORY_ROL`."""
    return datos.get("agent_type") or datos.get("agentType") or os.environ.get("FACTORY_ROL")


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


LIBRERIAS_DISENO = ("design-taste-frontend", "frontend-design", "web-design-guidelines", "awwwards-web-design", "ui-ux-pro-max", "impeccable")


def libreria_diseno(raiz: Path) -> tuple[str | None, str | None]:
    """Librería de `design.library` en `raiz/settings.json`.

    Devuelve `(valor, None)` con `ninguna` si no hay bloque o no hay librería, `(None, motivo)` si la
    configuración no es válida.
    """
    ruta = raiz / "settings.json"
    if not ruta.exists():
        return "ninguna", None
    try:
        ajustes = json.loads(ruta.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        ajustes = None
    if not isinstance(ajustes, dict):
        return None, "settings.json no se puede leer o no es un objeto JSON"
    diseno = ajustes.get("design", {})
    if not isinstance(diseno, dict):
        return None, "`design` debe ser un objeto"
    libreria = diseno.get("library", "ninguna")
    if not isinstance(libreria, str):
        return None, "`design.library` debe ser un texto"
    if libreria == "ninguna" or libreria in LIBRERIAS_DISENO:
        return libreria, None
    return None, f"`design.library`: «{libreria}» no es una librería conocida"


def operaciones_de_parche(parche: str) -> list[tuple[str, str]]:
    """Cabeceras del parche como (tipo, ruta). Dentro de un `Update File`, una línea sangrada es contexto."""
    operaciones, actualizando = [], False
    for linea in parche.splitlines():
        cabecera = CABECERA_PARCHE.match(linea if actualizando else linea.lstrip())
        if cabecera:
            tipo, ruta = cabecera.groups()
            operaciones.append((tipo, ruta))
            actualizando = tipo in ("Update File", "Move to")
    return operaciones


def rutas_de_parche(parche: str) -> list[str]:
    return [ruta for _, ruta in operaciones_de_parche(parche)]


def _argumentos(datos: dict) -> dict | None:
    """Argumentos de la herramienta como objeto; un texto suelto se toma como parche."""
    argumentos = datos.get("tool_input") or datos.get("toolArgs")
    if isinstance(argumentos, str) and not INICIO_PARCHE.match(argumentos):
        argumentos = json.loads(argumentos)
    if isinstance(argumentos, str):
        return {"patch": argumentos}
    return argumentos if isinstance(argumentos, dict) else None


def _ruta_normal(argumentos: dict) -> str | None:
    ruta = argumentos.get("file_path") or argumentos.get("filePath") or argumentos.get("path")
    return ruta if isinstance(ruta, str) and ruta else None


def _parches(argumentos: dict) -> list[str]:
    return [v for v in argumentos.values() if isinstance(v, str) and INICIO_PARCHE.match(v)]


def _absolutas(datos: dict, rutas: list[str]) -> list[str]:
    cwd = datos.get("cwd") or os.getcwd()
    return [os.path.join(cwd, r.strip().replace("\\", "/")) for r in rutas]


def rutas_de(datos: dict) -> list[str]:
    """Rutas que toca la edición: la del argumento o todas las de un `apply_patch`."""
    argumentos = _argumentos(datos)
    if argumentos is None:
        return []
    ruta = _ruta_normal(argumentos)
    if ruta:
        # Una escritura normal: su contenido no se interpreta aunque parezca un parche.
        return _absolutas(datos, [ruta])
    return _absolutas(datos, [r for parche in _parches(argumentos) for r in rutas_de_parche(parche)])


def rutas_destructivas_de(datos: dict) -> list[str]:
    """Rutas que la edición borra o mueve. Una escritura normal no borra nada.

    En un parche cuentan `Delete File`, `Move to` y el origen de un `Update File` que se mueve.
    """
    argumentos = _argumentos(datos)
    if argumentos is None or _ruta_normal(argumentos):
        return []
    rutas = []
    for parche in _parches(argumentos):
        operaciones = operaciones_de_parche(parche)
        for indice, (tipo, ruta) in enumerate(operaciones):
            siguiente = operaciones[indice + 1][0] if indice + 1 < len(operaciones) else None
            if tipo in ("Delete File", "Move to") or (tipo == "Update File" and siguiente == "Move to"):
                rutas.append(ruta)
    return _absolutas(datos, rutas)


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
