"""Abre cada agente en su pestaña de Herdr, con una terminal que lleva el nombre del rol.

Uso (desde cualquier directorio):
    python scripts/despertar_equipo.py [rol ...]

Sin roles prepara todos los de `.agents/` salvo el orquestador y los desactivados en `roles`
de `settings.json`. Cada rol arranca con la `cli` que le da `herdr` en
`settings.json`; su modelo lo fija el adaptador de esa CLI (`claude.models` o `copilot.models`).
Reutiliza las terminales vivas y no envía tareas ni inicia fases.
Sale con código 1 si no puede preparar alguno de los roles.
"""

import json
import os
import subprocess
import sys
import time
from collections.abc import Callable
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
# Reutiliza `roles_de_fabrica` y `roles_desactivados` de los hooks, para no duplicar la validación de `roles`.
sys.path.insert(0, str(RAIZ / ".hooks"))
sys.dont_write_bytecode = True

from comun import roles_de_fabrica, roles_desactivados  # noqa: E402

ORQUESTADOR = "orquestador"
INTENTOS_PESTANA = 20
ESPERA_PESTANA = 0.25
WINDOWS = os.name == "nt"
CLIS = {
    "copilot": "copilot --agent {rol} --autopilot --yolo --name {rol}",
    "claude": "claude --agent {rol} --permission-mode auto --name {rol}",
}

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


def comando_agente(rol: str, ajuste: dict) -> str:
    cli = ajuste.get("cli", "copilot")
    comando = CLIS[cli].format(rol=rol)
    if cli == "copilot":
        # Copilot no pasa el rol de `--agent` a los hooks: `limitar_por_rol.py` lo lee de aquí.
        comando = (f"set FACTORY_ROL={rol}&&" if WINDOWS else f"FACTORY_ROL={rol} ") + comando
    return comando


def leer_ajustes(raiz: Path) -> dict:
    try:
        ajustes = json.loads((raiz / "settings.json").read_text(encoding="utf-8-sig"))
        if isinstance(ajustes["herdr"]["enabled"], bool):
            return ajustes
    except (OSError, ValueError, KeyError, TypeError):
        pass
    raise ErrorHerdr("settings.json no se puede leer o no define `herdr.enabled`.")


def elegir_roles(raiz: Path, pedidos: list[str], desactivados: frozenset[str] = frozenset()) -> list[str]:
    """Roles a preparar: los pedidos, sin repetidos, o todos los de `.agents/` salvo los desactivados.

    Lanza `ErrorHerdr` si un pedido no existe o está desactivado.
    """
    disponibles = sorted(roles_de_fabrica(raiz) - {ORQUESTADOR})
    if not pedidos:
        return [rol for rol in disponibles if rol not in desactivados]
    invalidos = [rol for rol in pedidos if rol not in disponibles]
    if invalidos:
        raise ErrorHerdr(f"roles no válidos: {', '.join(invalidos)}. Usa: {', '.join(disponibles)}.")
    if apagados := [rol for rol in dict.fromkeys(pedidos) if rol in desactivados]:
        raise ErrorHerdr(f"roles desactivados en `roles` de settings.json: {', '.join(apagados)}.")
    return list(dict.fromkeys(pedidos))


def validar_ajuste(ajuste: object, donde: str) -> dict:
    if not isinstance(ajuste, dict):
        raise ErrorHerdr(f"{donde} debe ser un objeto.")
    if "model" in ajuste:
        raise ErrorHerdr(f"{donde}: el modelo se fija en `claude.models` o `copilot.models`.")
    if sobran := set(ajuste) - {"cli"}:
        raise ErrorHerdr(f"{donde} tiene claves desconocidas: {', '.join(sorted(sobran))}.")
    if ajuste.get("cli", "copilot") not in list(CLIS):
        raise ErrorHerdr(f"{donde}: `cli` debe ser {' o '.join(CLIS)}.")
    return ajuste


def leer_agentes(raiz: Path, ajustes: dict) -> dict:
    """Devuelve el ajuste efectivo de cada rol: `herdr.defaults` más su entrada en `herdr.roles`."""
    herdr = ajustes["herdr"]
    if sobran := set(herdr) - {"enabled", "defaults", "roles"}:
        raise ErrorHerdr(f"settings.json: `herdr` tiene claves desconocidas: {', '.join(sorted(sobran))}.")
    comunes = validar_ajuste(herdr.get("defaults", {}), "settings.json: `herdr.defaults`")
    propios = herdr.get("roles", {})
    if not isinstance(propios, dict):
        raise ErrorHerdr("settings.json: `herdr.roles` debe ser un objeto.")
    roles = elegir_roles(raiz, [])
    if invalidos := set(propios) - set(roles):
        raise ErrorHerdr(f"settings.json: roles no válidos en `herdr.roles`: {', '.join(sorted(invalidos))}.")
    efectivos = {}
    for rol in roles:
        propio = validar_ajuste(propios.get(rol, {}), f"settings.json: `herdr.roles.{rol}`")
        efectivos[rol] = comunes | propio
    return efectivos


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


def preparar(
    rol: str, ajuste: dict, espacio: str, raiz: Path, orden: Ejecutor, pausa: Callable[[float], None]
) -> str:
    """Deja el rol en una terminal viva con su nombre; indica si la ha creado o reutilizado."""
    vivas = consultar(orden, "hc", "ls", "--json").get("terminals", [])
    if any(t.get("name") == rol and t.get("state") == "live" for t in vivas):
        return "reutilizado"
    if any(p["name"] == rol for p in pestanas(orden, espacio)):
        raise ErrorHerdr(f"ya hay una pestaña `{rol}` sin una terminal con ese nombre; revísala.")
    creada = consultar(
        orden, "hc", "run", "--bg", "--json", "--name", rol, "--cwd", str(raiz),
        "--outlive-parent", "--label", f"herdr.space={espacio}", comando_agente(rol, ajuste),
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
        if not ajustes["herdr"]["enabled"]:
            raise ErrorHerdr("`herdr.enabled` es false en settings.json: delega con agentes de la sesión.")
        desactivados, motivo = roles_desactivados(raiz)
        if motivo:
            raise ErrorHerdr(motivo)
        agentes = leer_agentes(raiz, ajustes)
        roles = elegir_roles(raiz, argumentos, desactivados)
        espacio = espacio_activo(orden)
    except ErrorHerdr as error:
        print(error, file=sys.stderr)
        return 1
    fallos = 0
    for rol in roles:
        try:
            print(f"{rol}: {preparar(rol, agentes[rol], espacio, raiz, orden, pausa)}")
        except ErrorHerdr as error:
            fallos += 1
            print(f"{rol}: error: {error}")
    return 1 if fallos else 0


if __name__ == "__main__":
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
