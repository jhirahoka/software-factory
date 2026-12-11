"""Hook previo a editar: bloquea los cambios a evidencias existentes de `.specs/`.

Sale con código 2 si la ruta es un archivo existente dentro de una carpeta `evidencias`
de las especificaciones de esta fábrica y con 0 en cualquier otro caso, incluida la
creación de una evidencia nueva.
"""

import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True

from comun import RAIZ, bloquear_si, normalizar  # noqa: E402

MOTIVO = (
    "Bloqueado: las evidencias existentes no se modifican. "
    "Registra el resultado en una evidencia nueva, con otro nombre de archivo."
)


def esta_protegida(ruta: str) -> bool:
    destino = normalizar(ruta)
    specs = normalizar(str(RAIZ / ".specs")) + os.sep
    if not destino.startswith(specs) or not os.path.isfile(destino):
        return False
    carpetas = Path(destino[len(specs):]).parts[:-1]
    return os.path.normcase("evidencias") in carpetas


if __name__ == "__main__":
    sys.exit(bloquear_si(esta_protegida, MOTIVO))
