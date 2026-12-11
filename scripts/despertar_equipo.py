"""Abre cada agente en su pestaña de Herdr, con una terminal que lleva el nombre del rol.

Uso (desde cualquier directorio):
    python scripts/despertar_equipo.py [rol ...]

Sin roles prepara todos los de `.agents/` salvo el orquestador (y `disenador-ui-ux` si
`ux-designer` es false). Reutiliza las terminales vivas y no envía tareas ni inicia fases.
Sale con código 1 si no puede preparar alguno de los roles.
"""

import json
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ORQUESTADOR = "orquestador"
DISENADOR = "disenador-ui-ux"
INTENTOS_PESTANA = 20
ESPERA_PESTANA = 0.25

Ejecutor = Callable[..., str]


class ErrorHerdr(Exception):
    """Motivo por el que no se puede preparar el equipo o uno de sus roles."""


def ejecutar(*orden: str) -> str:
    try:
        resultado = subprocess.run(orden, capture_output=True, encoding="utf-8", errors="replace")
    except OSError as error:
        raise ErrorHerdr(f"no se puede ejecutar `{orden[0]}`: {error}") from error
    if resultado.returncode:
        detalle = (resultado.stderr or resultado.stdout).strip()
        raise ErrorHerdr(f"`{' '.join(orden[:3])}` falló: {detalle}")
    return resultado.stdout


def consultar(orden: Ejecutor, *argumentos: str) -> dict:
    try:
        return json.loads(orden(*argumentos))
    except ValueError as error:
        raise ErrorHerdr(f"respuesta ilegible de `{' '.join(argumentos)}`") from error


def comando_agente(rol: str) -> str:
    return f"copilot --agent {rol} --autopilot --yolo --name {rol}"


def leer_ajustes(raiz: Path) -> dict:
    try:
        ajustes = json.loads((raiz / "settings.json").read_text(encoding="utf-8-sig"))
        if all(isinstance(ajustes[c], bool) for c in ("herdr", "ux-designer")):
            return ajustes
    except (OSError, ValueError, KeyError, TypeError):
        pass
    raise ErrorHerdr("settings.json no se puede leer o no define `herdr` y `ux-designer`.")


def elegir_roles(raiz: Path, pedidos: list[str], con_ux: bool) -> list[str]:
    disponibles = sorted(a.name.removesuffix(".agent.md") for a in (raiz / ".agents").glob("*.agent.md"))
    disponibles = [rol for rol in disponibles if rol != ORQUESTADOR]
    if not pedidos:
        return [rol for rol in disponibles if con_ux or rol != DISENADOR]
    invalidos = [rol for rol in pedidos if rol not in disponibles]
    if invalidos:
        raise ErrorHerdr(f"roles no válidos: {', '.join(invalidos)}. Usa: {', '.join(disponibles)}.")
    return list(dict.fromkeys(pedidos))


def espacio_activo(orden: Ejecutor) -> str:
    estado = consultar(orden, "herdr-app", "status")
    if estado.get("errors"):
        raise ErrorHerdr(f"Herdr informa errores: {estado['errors']}")
    if not estado.get("space"):
        raise ErrorHerdr("Herdr no tiene un espacio activo.")
    return estado["space"]


def pestanas(orden: Ejecutor, espacio: str) -> list[dict]:
    espacios = consultar(orden, "herdr-app", "ls").get("spaces", [])
    return [p for e in espacios if e["id"] == espacio for p in e["tabs"]]


def preparar(rol: str, espacio: str, raiz: Path, orden: Ejecutor, pausa: Callable[[float], None]) -> str:
    """Deja el rol en una terminal viva con su nombre; indica si la ha creado o reutilizado."""
    vivas = consultar(orden, "hc", "ls", "--json").get("terminals", [])
    if any(t.get("name") == rol and t.get("state") == "live" for t in vivas):
        return "reutilizado"
    if any(p["name"] == rol for p in pestanas(orden, espacio)):
        raise ErrorHerdr(f"ya hay una pestaña `{rol}` sin una terminal con ese nombre; revísala.")
    creada = consultar(
        orden, "hc", "run", "--bg", "--json", "--name", rol, "--cwd", str(raiz),
        "--outlive-parent", "--label", f"herdr.space={espacio}", comando_agente(rol),
    )
    for _ in range(INTENTOS_PESTANA):
        for pestana in pestanas(orden, espacio):
            if any(t["terminal"] == creada["address"] for t in pestana["terminals"]):
                orden("herdr-app", "do", "tab.rename", "--id", pestana["id"], "--name", rol)
                return "creado"
        pausa(ESPERA_PESTANA)
    raise ErrorHerdr(f"la terminal `{rol}` está en marcha, pero no aparece su pestaña.")


def main(
    argumentos: list[str],
    raiz: Path = RAIZ,
    orden: Ejecutor = ejecutar,
    pausa: Callable[[float], None] = time.sleep,
) -> int:
    try:
        ajustes = leer_ajustes(raiz)
        if not ajustes["herdr"]:
            raise ErrorHerdr("`herdr` es false en settings.json: delega con agentes de la sesión.")
        roles = elegir_roles(raiz, argumentos, ajustes["ux-designer"])
        espacio = espacio_activo(orden)
    except ErrorHerdr as error:
        print(error, file=sys.stderr)
        return 1
    fallos = 0
    for rol in roles:
        try:
            print(f"{rol}: {preparar(rol, espacio, raiz, orden, pausa)}")
        except ErrorHerdr as error:
            fallos += 1
            print(f"{rol}: error: {error}")
    return 1 if fallos else 0


if __name__ == "__main__":
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
