"""Verifica la sincronía de la fábrica y, opcionalmente, regenera los adaptadores.

Uso (desde cualquier directorio):
    python .skills/mantenimiento-fabrica/scripts/verificar_sincronia.py [--raiz RUTA] [--regenerar] [--grafo]

Comprueba:
  1. Cada agente de `.agents/` tiene adaptador en `.claude/agents/` y `.github/agents/`
     con el mismo nombre y descripción, y con su definición completa.
  2. Cada skill de `.skills/` tiene adaptador en `.claude/skills/` y `.github/skills/`
     con el mismo nombre y descripción.
  3. No hay adaptadores huérfanos (sin fuente portable).
  4. La tabla «Skills operativos» del README enumera todos los skills de `.skills/`.
  5. La tabla «Agentes» del README enumera exactamente los agentes de `.agents/`.
  6. El frontmatter de cada agente contiene solo `name` y `description`.
  7. Los enlaces relativos de los Markdown de la fábrica apuntan a archivos existentes.
  8. La configuración de los hooks de `.hooks/` está al día en cada plataforma.
  9. `claude.models` y `copilot.models` de `settings.json` nombran agentes existentes, y
     los adaptadores de `.claude/agents/` y `.github/agents/` llevan ese modelo.

Con --regenerar reescribe los adaptadores y la configuración de hooks (no borra huérfanos).
Con --grafo, si no hay problemas, actualiza el grafo de graphify (con el intérprete de
`graphify-out/.graphify_python` si el ejecutable falla, como indica guides/graphify.md).
Sale con código 1 si quedan problemas o si graphify falla.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

PLANTILLA_AGENTE = """---
name: {name}
description: {description}
---

<!-- Generado desde .agents/{name}.agent.md: no lo edites. -->

{cuerpo}
"""

PLANTILLA_SKILL = """---
name: {name}
description: {description}
---

# {name}

Carga y sigue el skill portable en [../../../.skills/{name}/SKILL.md](../../../.skills/{name}/SKILL.md).
Usa sus referencias desde ese directorio portable. No dupliques ni mantengas una version independiente.
"""

# Evento y herramientas (Claude Code, Copilot) de cada hook: `.hooks/<nombre con guiones bajos>.py`.
EDICION = ("Edit|Write", "edit|create|apply_patch")
HOOKS = {
    "proteger-adaptadores": ("PreToolUse", *EDICION),
    "proteger-evidencias": ("PreToolUse", *EDICION),
    "limitar-por-rol": (
        "PreToolUse",
        "Edit|Write|NotebookEdit|Bash|PowerShell",
        "edit|create|apply_patch|bash|powershell",
    ),
    "compuerta-delegacion": ("PreToolUse", "Agent|Bash|PowerShell", "task|bash|powershell"),
    "comprobar-sincronia": ("PostToolUse", *EDICION),
    "validar-proyectos": ("PostToolUse", *EDICION),
    "cargar-contexto": ("SessionStart", *EDICION),
}
MODULO_COMUN = ".hooks/comun.py"

# Carpetas de adaptadores que llevan modelo por rol, y su clave en `settings.json`.
PLATAFORMAS = {".claude/agents/": "claude", ".github/agents/": "copilot"}
# El nombre va al frontmatter del adaptador: sin espacios ni saltos de línea.
MODELO = re.compile(r"\w[\w.:/-]*")


def script_hook(nombre: str) -> str:
    return f".hooks/{nombre.replace('-', '_')}.py"


def comando_claude(nombre: str) -> str:
    """Comando sin variables de shell: Copilot también lee esta configuración y en PowerShell
    `${CLAUDE_PROJECT_DIR}` queda vacía, Python no encuentra el script y su código 2 bloquea.
    """
    script = script_hook(nombre)
    return (
        "python -c \"import os,runpy,sys; "
        f"s=os.path.join(os.environ.get('CLAUDE_PROJECT_DIR') or '.', '{script}'); "
        "sys.path.insert(0, os.path.dirname(s)); runpy.run_path(s, run_name='__main__')\""
    )


def matcher(evento: str, herramientas: str) -> dict:
    """Solo los eventos de herramientas filtran por nombre."""
    return {"matcher": herramientas} if evento.endswith("ToolUse") else {}


HOOKS_CLAUDE = {
    evento: [
        {
            **matcher(evento, herramientas),
            "hooks": [
                {"type": "command", "command": comando_claude(n)}
                for n, (e, h, _) in HOOKS.items()
                if (e, h) == (evento, herramientas)
            ],
        }
        for herramientas in dict.fromkeys(h for e, h, _ in HOOKS.values() if e == evento)
    ]
    for evento in dict.fromkeys(e for e, _, _ in HOOKS.values())
}


def hooks_copilot(nombre: str) -> dict:
    evento, _, herramientas = HOOKS[nombre]
    return {
        "version": 1,
        "hooks": {
            evento[0].lower() + evento[1:]: [
                {
                    "type": "command",
                    **matcher(evento, herramientas),
                    "cwd": ".",
                    "bash": f"python3 {script_hook(nombre)}",
                    "powershell": f"python {script_hook(nombre)}",
                }
            ]
        },
    }


EXCLUIDOS = {".git", "node_modules", "graphify-out", ".specs", ".tmp"}
ENLACE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def leer_frontmatter(ruta: Path) -> dict[str, str]:
    texto = ruta.read_text(encoding="utf-8")
    if not texto.startswith("---"):
        return {}
    bloque = texto.split("---", 2)[1]
    datos = {}
    for linea in bloque.splitlines():
        if ":" in linea:
            clave, valor = linea.split(":", 1)
            datos[clave.strip()] = valor.strip()
    return datos


def cuerpo_agente(ruta: Path) -> str:
    """Definición sin frontmatter; los adaptadores están una carpeta más abajo que la fuente."""
    partes = ruta.read_text(encoding="utf-8").split("---", 2)
    return partes[-1].strip().replace("](../", "](../../")


def escribir(ruta: Path, contenido: str) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_bytes(contenido.encode("utf-8"))


def fuentes(raiz: Path) -> tuple[dict[str, dict], dict[str, dict]]:
    agentes = {
        p.name.removesuffix(".agent.md"): leer_frontmatter(p)
        for p in sorted((raiz / ".agents").glob("*.agent.md"))
    }
    skills = {
        p.parent.name: leer_frontmatter(p)
        for p in sorted((raiz / ".skills").glob("*/SKILL.md"))
    }
    return agentes, skills


def modelos_por_rol(raiz: Path, agentes: dict) -> tuple[dict[str, dict | None], list[str]]:
    """Modelos de cada plataforma según `<plataforma>.models` de `settings.json`.

    Una plataforma con ajustes no válidos queda en None. Claude Code no admite `auto`: es
    como no indicar modelo.
    """
    ruta = raiz / "settings.json"
    modelos: dict[str, dict | None] = dict.fromkeys(PLATAFORMAS.values(), {})
    if not ruta.exists():
        return modelos, []
    try:
        ajustes = json.loads(ruta.read_text(encoding="utf-8-sig"))
        if not isinstance(ajustes, dict):
            raise ValueError
    except (OSError, ValueError):
        return dict.fromkeys(modelos), ["settings.json ilegible: no se pueden leer los modelos por rol"]
    problemas = []
    for plataforma in modelos:
        try:
            propios = ajustes.get(plataforma, {}).get("models", {})
            erroneos = [
                f"{rol}: {modelo!r}"
                for rol, modelo in propios.items()
                if rol not in agentes or not (isinstance(modelo, str) and MODELO.fullmatch(modelo))
            ]
        except AttributeError:
            erroneos = ["no es un objeto"]
        if erroneos:
            modelos[plataforma] = None
            problemas.append(f"settings.json: rol o modelo no válido en `{plataforma}.models`: {', '.join(erroneos)}")
        else:
            modelos[plataforma] = {r: m for r, m in propios.items() if (plataforma, m) != ("claude", "auto")}
    return modelos, problemas


def adaptadores() -> list[tuple[str, str, str]]:
    """Devuelve (tipo, patrón de ruta, plantilla) de cada familia de adaptadores."""
    return [
        ("agente", ".claude/agents/{n}.md", PLANTILLA_AGENTE),
        ("agente", ".github/agents/{n}.agent.md", PLANTILLA_AGENTE),
        ("skill", ".claude/skills/{n}/SKILL.md", PLANTILLA_SKILL),
        ("skill", ".github/skills/{n}/SKILL.md", PLANTILLA_SKILL),
    ]


def verificar_adaptadores(raiz: Path, regenerar: bool) -> list[str]:
    agentes, skills = fuentes(raiz)
    modelos, problemas = modelos_por_rol(raiz, agentes)
    por_tipo = {"agente": agentes, "skill": skills}
    for tipo, patron, plantilla in adaptadores():
        origen = por_tipo[tipo]
        plataforma = PLATAFORMAS.get(patron.split("{n}")[0])
        propios = modelos[plataforma] if plataforma else {}
        # Sin ajustes válidos no se reescriben: perderían el modelo que ya tienen.
        for nombre, meta in {} if propios is None else origen.items():
            ruta = raiz / patron.format(n=nombre)
            cuerpo = cuerpo_agente(raiz / ".agents" / f"{nombre}.agent.md") if tipo == "agente" else ""
            esperado = plantilla.format(name=nombre, description=meta.get("description", ""), cuerpo=cuerpo)
            if nombre in propios:
                esperado = esperado.replace("\n---\n", f"\nmodel: {propios[nombre]}\n---\n", 1)
            if regenerar:
                if not ruta.exists() or ruta.read_text(encoding="utf-8") != esperado:
                    escribir(ruta, esperado)
                    print(f"regenerado: {ruta.relative_to(raiz).as_posix()}")
                continue
            if not ruta.exists():
                problemas.append(f"falta adaptador de {tipo} '{nombre}': {patron.format(n=nombre)}")
            elif ruta.read_text(encoding="utf-8") != esperado:
                problemas.append(f"adaptador desincronizado: {ruta.relative_to(raiz).as_posix()}")
        # Huérfanos: adaptadores cuyo nombre no existe en las fuentes.
        base = raiz / patron.split("{n}")[0]
        if base.is_dir():
            for entrada in base.iterdir():
                nombre = entrada.name.removesuffix(".agent.md").removesuffix(".md")
                if nombre not in origen:
                    problemas.append(f"adaptador huérfano sin fuente: {entrada.relative_to(raiz).as_posix()}")
    return problemas


def verificar_hooks(raiz: Path, regenerar: bool) -> list[str]:
    ausentes = [r for r in (MODULO_COMUN, *map(script_hook, HOOKS)) if not (raiz / r).exists()]
    if ausentes:
        # Sin sus scripts, la configuración fallaría y bloquearía las ediciones.
        return [f"falta el script del hook: {r}" for r in ausentes]
    problemas = []
    # En Claude Code la configuración comparte archivo con otros ajustes: solo se toca «hooks».
    for relativa, esperado, solo_hooks in (
        (".claude/settings.json", HOOKS_CLAUDE, True),
        *((f".github/hooks/{n}.json", hooks_copilot(n), False) for n in HOOKS),
    ):
        ruta = raiz / relativa
        try:
            actual = json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}
        except ValueError:
            actual = None
        if not isinstance(actual, dict):
            problemas.append(f"configuración de hooks ilegible, corrígela a mano: {relativa}")
            continue
        nuevo = {**actual, "hooks": esperado} if solo_hooks else esperado
        if actual == nuevo:
            continue
        if regenerar:
            escribir(ruta, json.dumps(nuevo, indent=2, ensure_ascii=False) + "\n")
            print(f"regenerado: {relativa}")
        else:
            problemas.append(f"configuración de hooks desincronizada: {relativa}")
    return problemas


def verificar_readme(raiz: Path) -> list[str]:
    readme = raiz / "README.md"
    if not readme.exists():
        return ["no existe README.md"]
    texto = readme.read_text(encoding="utf-8")
    _, skills = fuentes(raiz)
    return [
        f"README no enumera el skill '{n}' en «Skills operativos»"
        for n in skills
        if f".skills/{n}/SKILL.md" not in texto
    ]


def verificar_tabla_agentes(raiz: Path) -> list[str]:
    readme = raiz / "README.md"
    if not readme.exists():
        return []
    seccion = re.search(r"^## Agentes\n(.*?)(?=^## |\Z)", readme.read_text(encoding="utf-8"), re.S | re.M)
    if not seccion:
        return ["README no tiene la sección «Agentes»"]
    en_tabla = set(re.findall(r"^\| `([^`]+)` \|", seccion.group(1), re.M))
    agentes, _ = fuentes(raiz)
    return [f"README no enumera el agente '{n}' en «Agentes»" for n in agentes if n not in en_tabla] + [
        f"README enumera el agente '{n}', que no existe en .agents/" for n in sorted(en_tabla - set(agentes))
    ]


def verificar_frontmatter_agentes(raiz: Path) -> list[str]:
    agentes, _ = fuentes(raiz)
    return [
        f"frontmatter de .agents/{n}.agent.md con campos extra: {', '.join(sorted(set(meta) - {'name', 'description'}))}"
        for n, meta in agentes.items()
        if set(meta) - {"name", "description"}
    ]


def actualizar_grafo(raiz: Path) -> bool:
    comando = ["update", "."]
    try:
        if subprocess.run(["graphify", *comando], cwd=raiz).returncode == 0:
            return True
    except OSError:
        pass
    marcador = raiz / "graphify-out" / ".graphify_python"
    python = marcador.read_text(encoding="utf-8").strip() if marcador.exists() else sys.executable
    print(f"graphify falló; reintento con {python} -m graphify")
    return subprocess.run([python, "-m", "graphify", *comando], cwd=raiz).returncode == 0


def verificar_enlaces(raiz: Path) -> list[str]:
    problemas = []
    for md in sorted(raiz.rglob("*.md")):
        if EXCLUIDOS & set(md.relative_to(raiz).parts):
            continue
        for destino in ENLACE.findall(md.read_text(encoding="utf-8")):
            if re.match(r"^[a-z]+:", destino) or destino.startswith("#"):
                continue
            ruta = destino.split("#", 1)[0].replace("\\", "/")
            if ruta and not (md.parent / ruta).exists():
                problemas.append(f"enlace roto en {md.relative_to(raiz).as_posix()}: {destino}")
    return problemas


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument("--regenerar", action="store_true", help="reescribe los adaptadores desde las fuentes")
    parser.add_argument("--grafo", action="store_true", help="actualiza el grafo de graphify si no hay problemas")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    raiz = args.raiz.resolve()

    problemas = (
        verificar_adaptadores(raiz, args.regenerar)
        + verificar_hooks(raiz, args.regenerar)
        + verificar_readme(raiz)
        + verificar_tabla_agentes(raiz)
        + verificar_frontmatter_agentes(raiz)
        + verificar_enlaces(raiz)
    )
    if problemas:
        print(f"{len(problemas)} problema(s):")
        for p in problemas:
            print(f"- {p}")
        if args.grafo:
            print("Grafo no actualizado: corrige primero los problemas.")
        return 1
    print("Sin problemas de sincronía.")
    if args.grafo and not actualizar_grafo(raiz):
        print("graphify no pudo actualizar el grafo.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
