"""Hook previo a delegar: aplica las compuertas SDLC a `arquitecto` y `desarrollador-angular`.

Cubre los agentes de la sesión y `hc send` a la terminal con el nombre del rol (Herdr).
Bloquea los roles desactivados en `roles` de `settings.json` y, si esa configuración no es
válida, todos los de la fábrica salvo `orquestador`.
Con `herdr.enabled: true` bloquea los agentes de sesión de la fábrica, salvo `orquestador`; también si `settings.json` no permite saberlo.

La delegación debe indicar su carpeta `.specs/<proyecto>/NNN-nombre`. `arquitecto` exige una
spec sin preguntas abiertas y `desarrollador-angular`, una evidencia de pruebas unitarias
(salvo si el rol que exige su compuerta en `roles.json` está desactivado; con un catálogo
inválido la compuerta se aplica). Excepción: el andamiaje que precede a las pruebas (un proyecto
registrado aún sin `angular.json`).
Sale con código 2 para bloquear y con 0 en cualquier otro caso.
"""

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

from comun import INICIO, RAIZ, VALOR, catalogo_roles, leer_entrada, roles_de_fabrica, roles_desactivados  # noqa: E402

REQUERIMIENTO = re.compile(r"\.specs[\\/]+([\w.-]+)[\\/]+(\d{3}-[\w-]+)")
PREGUNTAS = re.compile(r"^## Preguntas abiertas[ \t]*$(.*?)(?=^##? |\Z)", re.MULTILINE | re.DOTALL)
# `hc`, con o sin ruta y extensión; la ruta puede ir entre comillas.
HC = r"""(?:["'][^"'\n]*[\\/]hc(?:\.exe)?["']|(?:[^\s"';&|]*[\\/])?hc(?:\.exe)?)"""
# Separación entre argumentos, incluida la continuación de línea de Bash o PowerShell.
ESPACIO = r"(?:[ \t]|[\\`]\r?\n)+"
OPCIONES = rf"(?:{ESPACIO}(?:--(?:timeout|if)(?:=|{ESPACIO}){VALOR}|--[\w-]+))*"
ENVIO = re.compile(rf"{INICIO}{HC}{OPCIONES}{ESPACIO}send{OPCIONES}{ESPACIO}({VALOR})", re.MULTILINE)
# Mensaje de `guides/herdr-equipo.md` para preparar el equipo: no encarga ninguna fase.
ESPERA = (
    "El equipo está preparado en espera. No inicies tu fase, no redactes ni supongas una especificación, "
    "y no crees planes, tareas, pruebas ni cambios. Espera a que el usuario asigne y aclare la especificación "
    "y a que el orquestador te indique explícitamente tu fase. Se mantienen todas las compuertas SDLC/TDD "
    "y aprobaciones."
)
SOLO_ESPERA = re.compile(rf"""\s*(["']){re.escape(ESPERA)}\1{OPCIONES}\s*""")


def sin_preguntas(carpeta: Path) -> bool:
    spec = carpeta / "spec.md"
    if not spec.is_file():
        return False
    seccion = PREGUNTAS.search(spec.read_text(encoding="utf-8-sig"))
    return bool(seccion) and seccion[1].strip() == "Ninguna."


def con_pruebas(carpeta: Path) -> bool:
    return any((carpeta / "evidencias").glob("pruebas-unitarias*.md"))


# Condición de cada rol y lo que se le pide cuando no la cumple.
COMPUERTAS = {
    "arquitecto": (sin_preguntas, "spec.md con la sección «## Preguntas abiertas» y solo «Ninguna.»"),
    "desarrollador-angular": (con_pruebas, "una evidencia evidencias/pruebas-unitarias*.md"),
}


# Compuerta de `roles.json` que cada rol aplica; si requiere un rol desactivado, no se exige su condición.
ID_COMPUERTA = {"arquitecto": "sin-preguntas-abiertas", "desarrollador-angular": "pruebas-antes-de-implementar"}


def es_delegable(rol: str) -> bool:
    """Indica si `rol` es un agente de `.agents/` al que se puede delegar (todos salvo `orquestador`)."""
    return rol in roles_de_fabrica(RAIZ) - {"orquestador"}


def motivo_de_rol(rol: str) -> str | None:
    """Motivo de bloqueo si `rol` está desactivado en `settings.json` o si esa configuración no es válida.

    Devuelve `None` si el rol no es delegable o si puede delegarse.
    """
    if not es_delegable(rol):
        return None
    desactivados, motivo = roles_desactivados(RAIZ)
    if motivo:
        return (
            f"Bloqueado: la configuración de roles de settings.json no es válida ({motivo}). "
            f"Corrígela antes de delegar en {rol}."
        )
    if rol in desactivados:
        return (
            f"Bloqueado: {rol} está desactivado en settings.json. No le delegues: aplica a su fase lo que "
            "indica README.md, «Configuración de la fábrica»."
        )
    return None


def es_andamiaje(requerimientos: list[tuple[str, str]], encargo: str) -> bool:
    """Un andamiaje precede a las pruebas (fase 7): lo pide el encargo, la spec no tiene preguntas y el proyecto aún no es Angular."""
    carpetas = set(requerimientos)
    if len(carpetas) != 1 or "andamiaje" not in encargo.lower():
        return False
    proyecto, nombre = carpetas.pop()
    if not sin_preguntas(RAIZ / ".specs" / proyecto / nombre):
        return False
    try:
        registro = json.loads((RAIZ / "projects.json").read_text(encoding="utf-8-sig"))
        ruta = next(p["path"] for p in registro if p["name"] == proyecto)
    except (OSError, ValueError, KeyError, TypeError, StopIteration):
        return False
    return not (RAIZ / ruta / "angular.json").exists()


def motivo_de_encargo(rol: str, encargo: str) -> str | None:
    if rol not in COMPUERTAS:
        return None
    # Si la compuerta del catálogo ligada al rol requiere un rol desactivado, no se exige la evidencia. Si la
    # configuración o el catálogo no son válidos, la compuerta sigue aplicándose.
    desactivados = roles_desactivados(RAIZ)[0] or ()
    if any(c.get("id") == ID_COMPUERTA.get(rol) and c["requiere"] in desactivados for c in catalogo_roles(RAIZ).get("compuertas", [])):
        return None
    cumple, requisito = COMPUERTAS[rol]
    requerimientos = REQUERIMIENTO.findall(encargo)
    if requerimientos and all(cumple(RAIZ / ".specs" / proyecto / nombre) for proyecto, nombre in requerimientos):
        return None
    if rol == "desarrollador-angular" and es_andamiaje(requerimientos, encargo):
        return None
    return (
        f"Bloqueado: para delegar en {rol}, indica en el encargo la carpeta "
        f".specs/<proyecto>/NNN-nombre, que debe tener {requisito}."
    )


def herdr_activado() -> bool | None:
    """`herdr.enabled` de `settings.json`, o `None` si no se puede saber."""
    try:
        valor = json.loads((RAIZ / "settings.json").read_text(encoding="utf-8-sig"))["herdr"]["enabled"]
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return valor if isinstance(valor, bool) else None


def motivo_de_canal(rol: str) -> str | None:
    if not es_delegable(rol):
        return None
    activado = herdr_activado()
    if activado is False:
        return None
    if activado is None:
        return f"Bloqueado: settings.json no permite saber si herdr.enabled está activado. Corrígelo antes de delegar en {rol}."
    return (
        f"Bloqueado: con herdr.enabled: true, {rol} se ejecuta en su pestaña de Herdr, no como agente de sesión. "
        "Sigue guides/herdr-equipo.md; si Herdr no está disponible, informa el bloqueo."
    )


def envios(comando: str) -> list[tuple[str, str]]:
    """Rol destinatario y texto de cada `hc send`, que llega hasta el siguiente."""
    hallados = list(ENVIO.finditer(comando))
    finales = [h.start() for h in hallados[1:]] + [len(comando)]
    return [
        (h[1].strip("\"'").split("/")[-1], comando[h.end():fin])
        for h, fin in zip(hallados, finales)
    ]


def motivo_de_bloqueo(datos: dict) -> str | None:
    argumentos = datos.get("tool_input") or datos.get("toolArgs")
    if isinstance(argumentos, str):
        argumentos = json.loads(argumentos)
    if not isinstance(argumentos, dict):
        return None
    comando = argumentos.get("command")
    if isinstance(comando, str):
        motivos = (
            motivo_de_rol(rol) or motivo_de_encargo(rol, texto)
            for rol, texto in envios(comando)
            if not SOLO_ESPERA.fullmatch(texto)
        )
        return next(filter(None, motivos), None)
    rol = argumentos.get("subagent_type") or argumentos.get("agent_type")
    return motivo_de_rol(rol) or motivo_de_canal(rol) or motivo_de_encargo(rol, str(argumentos.get("prompt") or ""))


def main() -> int:
    datos, _ = leer_entrada()
    motivo = motivo_de_bloqueo(datos)
    if not motivo:
        return 0
    if "toolArgs" in datos:
        # Copilot no entrega stderr al agente: el motivo solo le llega en este formato.
        sys.stdout.reconfigure(encoding="utf-8")
        print(json.dumps({"permissionDecision": "deny", "permissionDecisionReason": motivo}, ensure_ascii=False))
    sys.stderr.reconfigure(encoding="utf-8")
    print(motivo, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
