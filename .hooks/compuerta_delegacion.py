"""Hook previo a delegar: aplica las compuertas SDLC a `arquitecto` y `desarrollador-angular`.

Cubre los agentes de la sesión y `hc send` a la terminal con el nombre del rol (Herdr).

La delegación debe indicar su carpeta `.specs/<proyecto>/NNN-nombre`. `arquitecto` exige una
spec sin preguntas abiertas y `desarrollador-angular`, una evidencia de pruebas unitarias.
Sale con código 2 para bloquear y con 0 en cualquier otro caso.
"""

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

from comun import INICIO, RAIZ, VALOR, leer_entrada  # noqa: E402

REQUERIMIENTO = re.compile(r"\.specs[\\/]+([\w.-]+)[\\/]+(\d{3}-[\w-]+)")
PREGUNTAS = re.compile(r"^## Preguntas abiertas[ \t]*$(.*?)(?=^##? |\Z)", re.MULTILINE | re.DOTALL)
# `hc`, con o sin ruta y extensión; la ruta puede ir entre comillas.
HC = r"""(?:["'][^"'\n]*[\\/]hc(?:\.exe)?["']|(?:[^\s"';&|]*[\\/])?hc(?:\.exe)?)"""
# Separación entre argumentos, incluida la continuación de línea de Bash o PowerShell.
ESPACIO = r"(?:[ \t]|[\\`]\r?\n)+"
OPCIONES = rf"(?:{ESPACIO}(?:--(?:timeout|if)(?:=|{ESPACIO}){VALOR}|--[\w-]+))*"
ENVIO = re.compile(rf"{INICIO}{HC}{OPCIONES}{ESPACIO}send{OPCIONES}{ESPACIO}({VALOR})", re.MULTILINE)
# Mensaje de `guides/herdr-equipo.md` para preparar el equipo: no encarga ninguna fase.
ESPERA = (
    "El equipo está preparado en espera. No inicies tu fase, no redactes ni supongas una especificación, "
    "y no crees planes, tareas, pruebas ni cambios. Espera a que el usuario asigne y aclare la especificación "
    "y a que el orquestador te indique explícitamente tu fase. Se mantienen todas las compuertas SDLC/TDD "
    "y aprobaciones."
)
SOLO_ESPERA = re.compile(rf"""\s*(["']){re.escape(ESPERA)}\1{OPCIONES}\s*""")


def sin_preguntas(carpeta: Path) -> bool:
    spec = carpeta / "spec.md"
    if not spec.is_file():
        return False
    seccion = PREGUNTAS.search(spec.read_text(encoding="utf-8-sig"))
    return bool(seccion) and seccion[1].strip() == "Ninguna."


def con_pruebas(carpeta: Path) -> bool:
    return any((carpeta / "evidencias").glob("pruebas-unitarias*.md"))


# Condición de cada rol y lo que se le pide cuando no la cumple.
COMPUERTAS = {
    "arquitecto": (sin_preguntas, "spec.md con la sección «## Preguntas abiertas» y solo «Ninguna.»"),
    "desarrollador-angular": (con_pruebas, "una evidencia evidencias/pruebas-unitarias*.md"),
}


def motivo_de_encargo(rol: str, encargo: str) -> str | None:
    if rol not in COMPUERTAS:
        return None
    cumple, requisito = COMPUERTAS[rol]
    requerimientos = REQUERIMIENTO.findall(encargo)
    if requerimientos and all(cumple(RAIZ / ".specs" / proyecto / nombre) for proyecto, nombre in requerimientos):
        return None
    return (
        f"Bloqueado: para delegar en {rol}, indica en el encargo la carpeta "
        f".specs/<proyecto>/NNN-nombre, que debe tener {requisito}."
    )


def envios(comando: str) -> list[tuple[str, str]]:
    """Rol destinatario y texto de cada `hc send`, que llega hasta el siguiente."""
    hallados = list(ENVIO.finditer(comando))
    finales = [h.start() for h in hallados[1:]] + [len(comando)]
    return [
        (h[1].strip("\"'").split("/")[-1], comando[h.end():fin])
        for h, fin in zip(hallados, finales)
    ]


def motivo_de_bloqueo(datos: dict) -> str | None:
    argumentos = datos.get("tool_input") or datos.get("toolArgs")
    if isinstance(argumentos, str):
        argumentos = json.loads(argumentos)
    if not isinstance(argumentos, dict):
        return None
    comando = argumentos.get("command")
    if isinstance(comando, str):
        motivos = (motivo_de_encargo(rol, texto) for rol, texto in envios(comando) if not SOLO_ESPERA.fullmatch(texto))
        return next(filter(None, motivos), None)
    rol = argumentos.get("subagent_type") or argumentos.get("agent_type")
    return motivo_de_encargo(rol, str(argumentos.get("prompt") or ""))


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
