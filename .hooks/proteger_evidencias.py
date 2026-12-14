"""Hook previo a editar: bloquea los cambios a evidencias existentes de `.specs/`.

Sale con código 2 si la ruta es un archivo existente dentro de una carpeta `evidencias`
de las especificaciones de esta fábrica y con 0 en cualquier otro caso, incluida la
creación de una evidencia nueva. El rol `documentador` puede editarlas, pero no borrarlas ni moverlas.
"""

import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True

from comun import RAIZ, leer_entrada, normalizar, rol_de, rutas_destructivas_de  # noqa: E402

MOTIVO = (
    "Bloqueado: las evidencias existentes no se modifican, borran ni mueven. "
    "Registra el resultado en una evidencia nueva, con otro nombre de archivo."
)


def esta_protegida(ruta: str) -> bool:
    destino = normalizar(ruta)
    specs = normalizar(str(RAIZ / ".specs")) + os.sep
    if not destino.startswith(specs) or not os.path.isfile(destino):
        return False
    carpetas = Path(destino[len(specs):]).parts[:-1]
    return os.path.normcase("evidencias") in carpetas


def main() -> int:
    datos, rutas = leer_entrada()
    if rol_de(datos) == "documentador":
        # El documentador puede editar evidencias, pero no borrarlas ni moverlas.
        rutas = rutas_destructivas_de(datos)
    if not any(map(esta_protegida, rutas)):
        return 0
    sys.stderr.reconfigure(encoding="utf-8")
    print(MOTIVO, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
