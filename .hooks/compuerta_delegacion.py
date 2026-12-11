"""Hook previo a delegar: aplica las compuertas SDLC a `arquitecto` y `desarrollador-angular`.

La delegación debe indicar su carpeta `.specs/<proyecto>/NNN-nombre`. `arquitecto` exige una
spec sin preguntas abiertas y `desarrollador-angular`, una evidencia de pruebas unitarias.
Sale con código 2 para bloquear y con 0 en cualquier otro caso.
"""

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

from comun import RAIZ, leer_entrada  # noqa: E402

REQUERIMIENTO = re.compile(r"\.specs[\\/]+([\w.-]+)[\\/]+(\d{3}-[\w-]+)")
PREGUNTAS = re.compile(r"^## Preguntas abiertas[ \t]*$(.*?)(?=^##? |\Z)", re.MULTILINE | re.DOTALL)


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


def motivo_de_bloqueo(datos: dict) -> str | None:
    argumentos = datos.get("tool_input") or datos.get("toolArgs")
    if isinstance(argumentos, str):
        argumentos = json.loads(argumentos)
    if not isinstance(argumentos, dict):
        return None
    rol = argumentos.get("subagent_type") or argumentos.get("agent_type")
    if rol not in COMPUERTAS:
        return None
    cumple, requisito = COMPUERTAS[rol]
    requerimientos = REQUERIMIENTO.findall(str(argumentos.get("prompt") or ""))
    if requerimientos and all(cumple(RAIZ / ".specs" / proyecto / nombre) for proyecto, nombre in requerimientos):
        return None
    return (
        f"Bloqueado: para delegar en {rol}, indica en el encargo la carpeta "
        f".specs/<proyecto>/NNN-nombre, que debe tener {requisito}."
    )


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
