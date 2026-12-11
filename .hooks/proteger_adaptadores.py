"""Hook previo a editar: bloquea los cambios a mano en los adaptadores de plataforma.

Lee por stdin la entrada JSON del hook (Claude Code o Copilot). Sale con código 2, y el
motivo en stderr, si la ruta está en una carpeta de adaptadores de esta fábrica; en
cualquier otro caso, incluida una entrada ilegible, sale con 0.
"""

import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PROTEGIDAS = (".claude/agents", ".claude/skills", ".github/agents", ".github/skills")


def normalizar(ruta: str) -> str:
    return os.path.normcase(os.path.realpath(ruta))


def ruta_de(datos: dict) -> str | None:
    argumentos = datos.get("tool_input") or datos.get("toolArgs")
    if isinstance(argumentos, str):
        argumentos = json.loads(argumentos)
    if not isinstance(argumentos, dict):
        return None
    ruta = argumentos.get("file_path") or argumentos.get("filePath") or argumentos.get("path")
    if not isinstance(ruta, str) or not ruta:
        return None
    return os.path.join(datos.get("cwd") or os.getcwd(), ruta.replace("\\", "/"))


def esta_protegida(ruta: str) -> bool:
    destino = normalizar(ruta)
    return any(destino.startswith(normalizar(str(RAIZ / carpeta)) + os.sep) for carpeta in PROTEGIDAS)


def main() -> int:
    try:
        datos = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        ruta = ruta_de(datos) if isinstance(datos, dict) else None
    except ValueError:
        return 0
    if ruta is None or not esta_protegida(ruta):
        return 0
    sys.stderr.reconfigure(encoding="utf-8")
    print(
        "Bloqueado: es un adaptador generado. Edita su fuente en .agents/ o .skills/ y ejecuta "
        "python .skills/mantenimiento-fabrica/scripts/verificar_sincronia.py --regenerar",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
