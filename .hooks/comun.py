"""Código común de los hooks: lectura de la entrada (Claude Code o Copilot), rutas y bloqueo."""

import json
import os
import sys
from collections.abc import Callable
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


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


def leer_entrada() -> tuple[dict, str] | None:
    """Devuelve la entrada del hook y su ruta, o None si es ilegible o no tiene ruta."""
    try:
        datos = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        ruta = ruta_de(datos) if isinstance(datos, dict) else None
    except ValueError:
        return None
    return None if ruta is None else (datos, ruta)


def bloquear_si(esta_protegida: Callable[[str], bool], motivo: str) -> int:
    """Devuelve 2, con el motivo en stderr, si la ruta de la entrada está protegida.

    En cualquier otro caso, incluida una entrada ilegible, devuelve 0.
    """
    entrada = leer_entrada()
    if entrada is None or not esta_protegida(entrada[1]):
        return 0
    sys.stderr.reconfigure(encoding="utf-8")
    print(motivo, file=sys.stderr)
    return 2
