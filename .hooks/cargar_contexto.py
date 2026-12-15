"""Hook de inicio de sesión: carga en contexto `settings.json` y el proyecto activo.

No bloquea ni modifica nada: lo que no puede leer lo indica en el propio texto.
"""

import json
import sys

sys.dont_write_bytecode = True

from comun import RAIZ, leer_entrada, libreria_diseno, roles_desactivados  # noqa: E402

AJUSTES = "settings.json"
REGISTRO = "projects.json"


def leer_json(nombre: str) -> object:
    """Contenido del archivo de la raíz, o `None` si no se puede leer."""
    try:
        return json.loads((RAIZ / nombre).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def textos(objeto: object, *claves: str) -> bool:
    return isinstance(objeto, dict) and all(isinstance(objeto.get(c), str) for c in claves)


def describir_libreria() -> str:
    valor, motivo = libreria_diseno(RAIZ)
    return f"Librería de diseño: {valor}" if motivo is None else f"Librería de diseño: desconocida; {motivo}"


def describir_ajustes() -> str:
    """Línea de `herdr.enabled`, de los roles desactivados y de la librería de diseño."""
    ajustes = leer_json(AJUSTES)
    herdr = ajustes.get("herdr") if isinstance(ajustes, dict) else None
    activado = herdr.get("enabled") if isinstance(herdr, dict) else None
    if isinstance(activado, bool):
        linea = f"{AJUSTES}: herdr.enabled={str(activado).lower()}"
    else:
        linea = f"{AJUSTES}: no se puede leer o no define `herdr.enabled` como true o false."
    desactivados, motivo = roles_desactivados(RAIZ)
    roles = f"desconocido; {motivo}" if motivo else ", ".join(sorted(desactivados)) or "ninguno"
    return f"{linea}\nRoles desactivados: {roles}\n{describir_libreria()}"


def describir_proyecto() -> str:
    invalido = f"Proyecto activo: desconocido; {REGISTRO} no se puede leer o no es válido."
    proyectos = leer_json(REGISTRO)
    if not (isinstance(proyectos, list)
            and all(isinstance(p, dict) and isinstance(p.get("active"), bool) for p in proyectos)):
        return invalido
    activos = [p for p in proyectos if p["active"]]
    if not activos:
        return "Proyecto activo: ninguno"
    if len(activos) > 1:
        return f"Proyecto activo: ambiguo; {REGISTRO} tiene más de un `active: true`."
    [proyecto] = activos
    specs = proyecto.get("specs", [])
    if not (textos(proyecto, "name", "path") and isinstance(specs, list)
            and all(textos(s, "path", "state") for s in specs)):
        return invalido
    lineas = [f"Proyecto activo: {proyecto['name']} (path: {proyecto['path']})"]
    lineas += [f"- spec {s['path']}: {s['state']}" for s in specs]
    return "\n".join(lineas)


def main() -> int:
    datos, _ = leer_entrada()
    texto = "\n".join(["Contexto de la fábrica al iniciar la sesión.", describir_ajustes(), describir_proyecto()])
    sys.stdout.reconfigure(encoding="utf-8")
    # Copilot solo admite JSON; Claude Code añade el texto plano al contexto.
    print(json.dumps({"additionalContext": texto}, ensure_ascii=False) if "sessionId" in datos else texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
