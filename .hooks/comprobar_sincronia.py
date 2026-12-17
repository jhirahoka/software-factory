"""Hook posterior a editar: verifica la sincronía de la fábrica y avisa al agente.

Solo actúa tras cambiar `README.md`, `settings.json`, `roles.json`, `.agents/` o `guides/`. Tras cambiar una
fuente (`settings.json`, `roles.json` o `.agents/`) regenera antes los adaptadores. Si quedan problemas,
los devuelve con `comun.avisar`.
"""

import os
import subprocess
import sys

sys.dont_write_bytecode = True

from comun import RAIZ, avisar, leer_entrada, normalizar  # noqa: E402

# Las fuentes de los adaptadores se regeneran; la documentación solo se comprueba.
FUENTES = (("settings.json", "roles.json"), (".agents",))
DOCUMENTOS = (("README.md",), ("guides",))
VERIFICADOR = ".agents/skills/mantenimiento-fabrica/scripts/verificar_sincronia.py"


def esta_en(ruta: str, grupo: tuple) -> bool:
    archivos, carpetas = grupo
    destino = normalizar(ruta)
    return destino in {normalizar(str(RAIZ / archivo)) for archivo in archivos} or any(
        destino.startswith(normalizar(str(RAIZ / carpeta)) + os.sep) for carpeta in carpetas
    )


def verificar(regenerar: bool) -> str | None:
    """Devuelve el informe del verificador si falla, o None si no hay problemas."""
    resultado = subprocess.run(
        [sys.executable, str(RAIZ / VERIFICADOR), *(["--regenerar"] if regenerar else [])],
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
    regenerar = any(esta_en(ruta, FUENTES) for ruta in rutas)
    if not regenerar and not any(esta_en(ruta, DOCUMENTOS) for ruta in rutas):
        return 0
    informe = verificar(regenerar)
    return 0 if informe is None else avisar(datos, informe)


if __name__ == "__main__":
    sys.exit(main())
