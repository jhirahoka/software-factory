"""Hook previo a editar: bloquea los cambios a mano en los adaptadores de plataforma.

Sale con código 2 si la ruta está en una carpeta de adaptadores de esta fábrica y con 0
en cualquier otro caso.
"""

import os
import sys

sys.dont_write_bytecode = True

from comun import RAIZ, bloquear_si, normalizar  # noqa: E402

PROTEGIDAS = (".claude/agents", ".claude/skills", ".github/agents", ".github/skills")
MOTIVO = (
    "Bloqueado: es un adaptador generado. Edita su fuente en .agents/ o .skills/ y ejecuta "
    "python .skills/mantenimiento-fabrica/scripts/verificar_sincronia.py --regenerar"
)


def esta_protegida(ruta: str) -> bool:
    destino = normalizar(ruta)
    return any(destino.startswith(normalizar(str(RAIZ / carpeta)) + os.sep) for carpeta in PROTEGIDAS)


if __name__ == "__main__":
    sys.exit(bloquear_si(esta_protegida, MOTIVO))
