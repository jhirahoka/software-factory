"""Hook posterior a editar: verifica la sincronía de la fábrica y avisa al agente.

Solo actúa tras cambiar `README.md`, `.agents/`, `.skills/` o `guides/`. Si hay problemas,
los devuelve en el formato de cada plataforma: en Claude Code, código 2 y stderr; en
Copilot, código 0 y `additionalContext` en stdout. No regenera ni modifica nada.
"""

import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True

from comun import RAIZ, leer_entrada, normalizar  # noqa: E402

ARCHIVO = "README.md"
CARPETAS = (".agents", ".skills", "guides")
VERIFICADOR = ".skills/mantenimiento-fabrica/scripts/verificar_sincronia.py"


def esta_vigilada(ruta: str) -> bool:
    destino = normalizar(ruta)
    return destino == normalizar(str(RAIZ / ARCHIVO)) or any(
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
    entrada = leer_entrada()
    if entrada is None or not esta_vigilada(entrada[1]):
        return 0
    informe = verificar()
    if informe is None:
        return 0
    if "toolArgs" in entrada[0]:
        sys.stdout.reconfigure(encoding="utf-8")
        print(json.dumps({"additionalContext": informe}, ensure_ascii=False))
        return 0
    sys.stderr.reconfigure(encoding="utf-8")
    print(informe, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
