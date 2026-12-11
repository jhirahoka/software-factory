"""Hook posterior a editar: verifica la sincronía de la fábrica y avisa al agente.

Solo actúa tras cambiar `README.md`, `settings.json`, `.agents/`, `.skills/` o `guides/`. Si hay problemas,
los devuelve con `comun.avisar`. No regenera ni modifica nada.
"""

import os
import subprocess
import sys

sys.dont_write_bytecode = True

from comun import RAIZ, avisar, leer_entrada, normalizar  # noqa: E402

ARCHIVOS = ("README.md", "settings.json")
CARPETAS = (".agents", ".skills", "guides")
VERIFICADOR = ".skills/mantenimiento-fabrica/scripts/verificar_sincronia.py"


def esta_vigilada(ruta: str) -> bool:
    destino = normalizar(ruta)
    return destino in {normalizar(str(RAIZ / archivo)) for archivo in ARCHIVOS} or any(
        destino.startswith(normalizar(str(RAIZ / carpeta)) + os.sep) for carpeta in CARPETAS
    )


def verificar() -> str | None:
    """Devuelve el informe del verificador si falla, o None si no hay problemas."""
    resultado = subprocess.run(
        [sys.executable, str(RAIZ / VERIFICADOR)],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    if resultado.returncode == 0:
        return None
    return f"La fábrica quedó desincronizada.\n{resultado.stdout}{resultado.stderr}"


def main() -> int:
    datos, rutas = leer_entrada()
    if not any(map(esta_vigilada, rutas)):
        return 0
    informe = verificar()
    return 0 if informe is None else avisar(datos, informe)


if __name__ == "__main__":
    sys.exit(main())
