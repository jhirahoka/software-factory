"""Hook posterior a editar: valida `projects.json` y avisa al agente.

Las reglas son las de `.agents/skills/gestion-proyectos/references/registro.md`; las fases válidas se
leen de la tabla SDLC del README. No bloquea ni modifica nada.
"""

import json
import os
import re
import sys

sys.dont_write_bytecode = True

from comun import RAIZ, avisar, leer_entrada, normalizar  # noqa: E402

REGISTRO = "projects.json"
FASE = re.compile(r"^\|\s*\d+\.\s*([^|]+?)\s*\|", re.M)


def es_texto(valor: object) -> bool:
    return isinstance(valor, str) and bool(valor)


def leer_fases() -> set[str]:
    try:
        return set(FASE.findall((RAIZ / "README.md").read_text(encoding="utf-8-sig")))
    except (OSError, ValueError):
        return set()


def revisar_spec(spec: object, fases: set[str]) -> list[str]:
    if not (isinstance(spec, dict) and es_texto(spec.get("path")) and es_texto(spec.get("state"))):
        return ["cada spec debe ser un objeto con `path` y `state` de texto"]
    problemas = []
    ruta, estado = spec["path"], spec["state"]
    if os.path.isabs(ruta) or not os.path.isfile(RAIZ / ruta):
        problemas.append(f"la spec '{ruta}' no es un archivo existente relativo a la fábrica")
    if fases and estado not in fases:
        problemas.append(f"`state` '{estado}' no es una fase SDLC del README")
    return problemas


def revisar_proyecto(proyecto: object, fases: set[str]) -> list[str]:
    if not isinstance(proyecto, dict):
        return ["no es un objeto"]
    problemas = [f"`{c}` debe ser un texto no vacío" for c in ("name", "path") if not es_texto(proyecto.get(c))]
    if not isinstance(proyecto.get("active"), bool):
        problemas.append("`active` debe ser true o false")
    specs = proyecto.get("specs", [])
    if not isinstance(specs, list):
        return [*problemas, "`specs` debe ser una lista"]
    if specs and not fases:
        problemas.append("no se puede leer la tabla de fases SDLC del README")
    return problemas + [p for spec in specs for p in revisar_spec(spec, fases)]


def revisar() -> list[str]:
    try:
        proyectos = json.loads((RAIZ / REGISTRO).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        return [f"no se puede leer como JSON: {error}"]
    if not isinstance(proyectos, list):
        return ["debe ser una lista de proyectos"]
    fases = leer_fases()
    problemas = [
        f"proyecto {numero}: {p}"
        for numero, proyecto in enumerate(proyectos, 1)
        for p in revisar_proyecto(proyecto, fases)
    ]
    if sum(isinstance(p, dict) and p.get("active") is True for p in proyectos) > 1:
        problemas.append("solo un proyecto puede tener `active: true`")
    return problemas


def main() -> int:
    datos, rutas = leer_entrada()
    registro = normalizar(str(RAIZ / REGISTRO))
    if not any(normalizar(ruta) == registro for ruta in rutas):
        return 0
    problemas = revisar()
    if not problemas:
        return 0
    return avisar(datos, "\n".join([f"{REGISTRO} no es válido:", *(f"- {p}" for p in problemas)]))


if __name__ == "__main__":
    sys.exit(main())
