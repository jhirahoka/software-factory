"""Verifica la sincronía de la fábrica y, opcionalmente, regenera los adaptadores.

Uso (desde cualquier directorio):
    python .agents/skills/mantenimiento-fabrica/scripts/verificar_sincronia.py [--raiz RUTA] [--regenerar]

Comprueba:
  1. Cada agente de `.agents/` tiene adaptador en `.claude/agents/` y `.github/agents/`
     con el mismo nombre y descripción, y con su definición completa.
  2. Cada skill de `.agents/skills/` tiene adaptador en `.claude/skills/` y `.github/skills/`
     con el mismo nombre y descripción.
  3. No hay adaptadores huérfanos (sin fuente portable).
  4. La tabla «Skills operativos» del README enumera todos los skills de `.agents/skills/`.
  5. La tabla «Agentes» del README enumera exactamente los agentes de `.agents/`.
  6. El frontmatter de cada agente contiene solo `name`, `description` y, en los revisores de
     solo lectura, `tools` o `disallowedTools` (solo el adaptador de Claude Code las aplica).
  7. Los enlaces relativos de los Markdown de la fábrica apuntan a archivos existentes.
  8. La configuración de los hooks de `.hooks/` está al día en cada plataforma.
  9. `claude.models` y `copilot.models` de `settings.json` nombran agentes existentes, y
     los adaptadores de `.claude/agents/` y `.github/agents/` llevan ese modelo.
 10. Solo se generan los skills y agentes de la librería de diseño elegida en `design.library`
     (`.hooks/comun.py`); las demás librerías no tienen adaptadores.
 11. Las tablas del README entre marcadores `<!-- generado:... -->` (fases de «Agentes» y «Roles
     desactivados») coinciden con `roles.json`.
 12. El texto de cada compuerta de `roles.json` aparece literal en su dueño (`sdlc-tdd`) y no se repite
     en otro Markdown (solo copias literales, no paráfrasis).

Con --regenerar reescribe los adaptadores, la configuración de hooks y las tablas generadas del
README, y retira los adaptadores de las librerías no elegidas (no borra huérfanos).
Sale con código 1 si quedan problemas.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

RAIZ_FABRICA = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RAIZ_FABRICA / ".hooks"))
from comun import LIBRERIAS_DISENO, libreria_diseno  # noqa: E402

PLANTILLA_AGENTE = """---
name: {name}
description: {description}
---

<!-- Generado desde {fuente}: no lo edites. -->

{cuerpo}
"""

PLANTILLA_SKILL = """---
name: {name}
description: {description}
---

# {name}

Carga y sigue el skill portable en [../../../.agents/skills/{name}/SKILL.md](../../../.agents/skills/{name}/SKILL.md).
Usa sus referencias desde ese directorio portable. No dupliques ni mantengas una version independiente.
"""

# Evento y herramientas (Claude Code, Copilot) de cada hook: `.hooks/<nombre con guiones bajos>.py`.
EDICION = ("Edit|Write", "edit|create|apply_patch")
HOOKS = {
    "proteger-adaptadores": ("PreToolUse", *EDICION),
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

# Agentes que aporta cada librería de diseño, en la carpeta de su skill. Solo se generan si es la elegida.
AGENTES_DE_LIBRERIA = {"impeccable": ".agents/skills/impeccable/agents"}
# Restricciones de herramientas que puede declarar un agente; solo el adaptador de Claude Code las aplica.
RESTRICCIONES = ("tools", "disallowedTools")
PERMITIDOS_AGENTE = {"name", "description", *RESTRICCIONES}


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


EXCLUIDOS = {".git", "node_modules", ".specs", ".tmp"}
ENLACE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


def desentrecomillar(valor: str) -> str:
    """Texto de un escalar YAML entre comillas, sin ellas; sin comillas, lo deja igual."""
    if len(valor) >= 2 and valor[0] == valor[-1] == '"':
        try:
            return json.loads(valor)
        except ValueError:
            return valor[1:-1]
    if len(valor) >= 2 and valor[0] == valor[-1] == "'":
        return valor[1:-1].replace("''", "'")
    return valor


def leer_frontmatter(ruta: Path) -> dict[str, str]:
    """Campos de primer nivel del frontmatter. Un escalar en bloque (`>`, `|`) se une en una línea."""
    texto = ruta.read_text(encoding="utf-8")
    if not texto.startswith("---"):
        return {}
    lineas = texto.split("---", 2)[1].splitlines()
    datos = {}
    i = 0
    while i < len(lineas):
        linea = lineas[i]
        i += 1
        if not linea.strip() or linea[0] in " \t" or ":" not in linea:
            continue
        clave, valor = (parte.strip() for parte in linea.split(":", 1))
        if re.fullmatch(r"[>|][+-]?", valor):
            continuacion = []
            while i < len(lineas) and (not lineas[i].strip() or lineas[i][0] in " \t"):
                continuacion.append(lineas[i].strip())
                i += 1
            valor = " ".join(parte for parte in continuacion if parte)
        else:
            valor = desentrecomillar(valor)
        datos[clave] = valor
    return datos


def valor_yaml(texto: str) -> str:
    """Escalar seguro para el frontmatter: plano si YAML lo leería igual; si no, entre comillas dobles."""
    plano = re.match(r"[^\s#&*!|>'\"%@`\-?:,\[\]{}]", texto) and not re.search(r": |\s#|:$|\s$", texto)
    return texto if plano or not texto else json.dumps(texto, ensure_ascii=False)


def generado_por_sincronia(ruta: Path, fuente: str, tipo: str, nombre: str) -> bool:
    """Si el adaptador lo escribió esta sincronía. Un archivo de otro origen no se borra nunca."""
    texto = ruta.read_text(encoding="utf-8")
    if tipo == "agente":
        return f"<!-- Generado desde {fuente}: no lo edites. -->" in texto
    return f"Carga y sigue el skill portable en [../../../.agents/skills/{nombre}/SKILL.md]" in texto


def cuerpo_agente(ruta: Path, carpeta_adaptador: Path) -> str:
    """Definición sin frontmatter, con los enlaces relativos recalculados desde la carpeta del adaptador."""
    cuerpo = ruta.read_text(encoding="utf-8").split("---", 2)[-1].strip()
    carpeta = carpeta_adaptador.resolve()

    def recalcular(enlace: re.Match) -> str:
        destino = enlace.group(1)
        if re.match(r"^[a-z]+:", destino) or destino.startswith("#"):
            return enlace.group(0)
        archivo, _, ancla = destino.partition("#")
        nuevo = os.path.relpath((ruta.parent / archivo).resolve(), carpeta).replace("\\", "/")
        return f"]({nuevo}{'#' + ancla if ancla else ''})"

    return re.sub(r"\]\(([^)\s]+)\)", recalcular, cuerpo)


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
        for p in sorted((raiz / ".agents" / "skills").glob("*/SKILL.md"))
    }
    return agentes, skills


def fuentes_de_libreria(raiz: Path) -> dict[tuple[str, str], tuple[str, Path, dict]]:
    """Skills y agentes de las librerías de diseño: {(tipo, nombre): (librería, ruta, frontmatter)}."""
    encontradas = {}
    for lib in LIBRERIAS_DISENO:
        ruta = raiz / ".agents" / "skills" / lib / "SKILL.md"
        if ruta.exists():
            encontradas[("skill", lib)] = (lib, ruta, leer_frontmatter(ruta))
    for lib, carpeta in AGENTES_DE_LIBRERIA.items():
        for p in sorted((raiz / carpeta).glob("*.agent.md")):
            encontradas[("agente", p.name.removesuffix(".agent.md"))] = (lib, p, leer_frontmatter(p))
    return encontradas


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
    elegida, motivo = libreria_diseno(raiz)
    if motivo:
        # Con una librería no válida no se toca ninguna: ni se genera ni se retira.
        # Si `settings.json` ilegible ya se avisó con los modelos, no se repite.
        if not any(p.startswith("settings.json ilegible") for p in problemas):
            problemas.append(f"settings.json: {motivo}")
    de_libreria = fuentes_de_libreria(raiz)
    propios_por_tipo = {
        "agente": {n: (raiz / ".agents" / f"{n}.agent.md", m) for n, m in agentes.items()},
        "skill": {
            n: (raiz / ".agents" / "skills" / n / "SKILL.md", m)
            for n, m in skills.items()
            if n not in LIBRERIAS_DISENO
        },
    }
    for tipo, patron, plantilla in adaptadores():
        propios = propios_por_tipo[tipo]
        de_tipo = {n: (lib, ruta, meta) for (t, n), (lib, ruta, meta) in de_libreria.items() if t == tipo}
        deseados = dict(propios)
        if motivo is None:
            deseados.update({n: (ruta, meta) for n, (lib, ruta, meta) in de_tipo.items() if lib == elegida})
        plataforma = PLATAFORMAS.get(patron.split("{n}")[0])
        propios_modelo = modelos[plataforma] if plataforma else {}
        # Sin ajustes válidos no se reescriben: perderían el modelo que ya tienen.
        for nombre, (ruta_fuente, meta) in {} if propios_modelo is None else deseados.items():
            ruta = raiz / patron.format(n=nombre)
            cuerpo = cuerpo_agente(ruta_fuente, ruta.parent) if tipo == "agente" else ""
            fuente = ruta_fuente.relative_to(raiz).as_posix()
            esperado = plantilla.format(
                name=nombre, description=valor_yaml(meta.get("description", "")), cuerpo=cuerpo, fuente=fuente
            )
            if nombre in propios_modelo:
                esperado = esperado.replace("\n---\n", f"\nmodel: {propios_modelo[nombre]}\n---\n", 1)
            if tipo == "agente" and plataforma == "claude":
                for clave in RESTRICCIONES:
                    if clave in meta:
                        esperado = esperado.replace("\n---\n", f"\n{clave}: {meta[clave]}\n---\n", 1)
            if regenerar:
                rel = ruta.relative_to(raiz).as_posix()
                if not ruta.exists():
                    escribir(ruta, esperado)
                    print(f"regenerado: {rel}")
                elif ruta.read_text(encoding="utf-8") != esperado:
                    # Solo se reescribe lo que escribió esta sincronía; un archivo ajeno se informa.
                    if generado_por_sincronia(ruta, fuente, tipo, nombre):
                        escribir(ruta, esperado)
                        print(f"regenerado: {rel}")
                    else:
                        problemas.append(f"no se sobrescribe, no lo generó la sincronía: {rel}")
                continue
            if not ruta.exists():
                problemas.append(f"falta adaptador de {tipo} '{nombre}': {patron.format(n=nombre)}")
            elif ruta.read_text(encoding="utf-8") != esperado:
                problemas.append(f"adaptador desincronizado: {ruta.relative_to(raiz).as_posix()}")
        if motivo is None:
            # Librerías no elegidas: su adaptador sobra. Solo se retira si lo escribió esta sincronía;
            # un archivo ajeno (p. ej. de una instalación oficial) se informa y se conserva.
            for nombre, (lib, ruta_fuente, _) in de_tipo.items():
                ruta = raiz / patron.format(n=nombre)
                if lib == elegida or not ruta.exists():
                    continue
                rel = ruta.relative_to(raiz).as_posix()
                fuente = ruta_fuente.relative_to(raiz).as_posix()
                if not regenerar:
                    problemas.append(f"adaptador de librería no elegida: {rel}")
                elif generado_por_sincronia(ruta, fuente, tipo, nombre):
                    ruta.unlink()
                    if tipo == "skill" and not any(ruta.parent.iterdir()):
                        ruta.parent.rmdir()
                    print(f"eliminado: {rel}")
                else:
                    problemas.append(f"no se borra, no lo generó la sincronía: {rel}")
        # Huérfanos: adaptadores cuyo nombre no existe en las fuentes.
        base = raiz / patron.split("{n}")[0]
        if base.is_dir():
            conocidos = set(propios) | set(de_tipo)
            for entrada in base.iterdir():
                nombre = entrada.name.removesuffix(".agent.md").removesuffix(".md")
                if nombre not in conocidos:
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
        if f".agents/skills/{n}/SKILL.md" not in texto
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


# Tablas del README que se generan desde `roles.json`, delimitadas por marcadores HTML.
TABLA_GENERADA = r"(<!-- generado:{nombre} -->\n)(.*?)(\n<!-- /generado:{nombre} -->)"
FILA_AGENTE = re.compile(r"^\| `([^`]+)` \| [^|]*? \| (.*) \|$")


def formatear_fases(fases: list[int], condicional: bool = False) -> str:
    """Enteros consecutivos como `a–b`, grupos separados por `, `: [8, 10, 11] -> "8, 10–11"."""
    grupos: list[list[int]] = []
    for fase in sorted(fases):
        if grupos and fase == grupos[-1][-1] + 1:
            grupos[-1].append(fase)
        else:
            grupos.append([fase])
    texto = ", ".join(str(g[0]) if len(g) == 1 else f"{g[0]}–{g[-1]}" for g in grupos)
    return f"{texto} (condicional)" if condicional else texto


def leer_roles(raiz: Path) -> tuple[dict | None, list[str]]:
    """Roles de `raiz/roles.json`; `(None, [])` si falta y `(None, [problema])` si no es válido."""
    ruta = raiz / "roles.json"
    if not ruta.exists():
        return None, []
    try:
        roles = json.loads(ruta.read_text(encoding="utf-8-sig")).get("roles")
    except (OSError, ValueError, AttributeError):
        roles = None
    if not isinstance(roles, dict):
        return None, ["roles.json no se puede leer o `roles` no es un objeto: no se pueden generar las tablas"]
    return roles, []


def generar_agentes(actual: str, roles: dict) -> tuple[str, list[str]]:
    """Reescribe la columna de fases de la tabla «Agentes» y conserva el resto de cada fila."""
    lineas, problemas, vistos = [], [], set()
    for linea in actual.split("\n"):
        fila = FILA_AGENTE.match(linea)
        if not fila:
            lineas.append(linea)
        elif fila[1] not in roles:
            problemas.append(f"README enumera el rol '{fila[1]}' en «Agentes», que no existe en roles.json")
            lineas.append(linea)
        else:
            vistos.add(fila[1])
            datos = roles[fila[1]]
            fases = formatear_fases(datos["fases"], bool(datos.get("condicional")))
            lineas.append(f"| `{fila[1]}` | {fases} | {fila[2]} |")
    problemas += [f"README no enumera el rol '{r}' de roles.json en «Agentes»" for r in roles if r not in vistos]
    return "\n".join(lineas), problemas


def generar_roles_desactivados(roles: dict) -> str:
    """Una fila por cada nota distinta de `sin_rol`, con los roles desactivables que la comparten."""
    grupos: dict[str, list[str]] = {}
    for rol, datos in roles.items():
        if datos.get("desactivable"):
            grupos.setdefault(datos["sin_rol"]["nota"], []).append(f"`{rol}`")
    filas = [f"| {', '.join(nombres)} | {nota} |" for nota, nombres in grupos.items()]
    return "\n".join(["| Rol desactivado | Qué pasa con su fase |", "|---|---|", *filas])


def verificar_tablas_generadas(raiz: Path, regenerar: bool) -> list[str]:
    """Comprueba (o con `regenerar`, reescribe) las tablas del README generadas desde `roles.json`."""
    readme = raiz / "README.md"
    roles, problemas = leer_roles(raiz)
    if roles is None or not readme.exists():
        return problemas
    original = texto = readme.read_text(encoding="utf-8")
    for nombre, cabecera, generar in (
        ("agentes", "| Agente | Fases | Rol |", lambda actual: generar_agentes(actual, roles)),
        (
            "roles-desactivados",
            "| Rol desactivado | Qué pasa con su fase |",
            lambda actual: (generar_roles_desactivados(roles), []),
        ),
    ):
        coincidencia = re.search(TABLA_GENERADA.format(nombre=nombre), texto, re.S)
        if not coincidencia:
            # Sin sus marcadores la tabla dejaría de compararse con el catálogo sin avisar.
            if re.search(f"^{re.escape(cabecera)}$", texto, re.M):
                problemas.append(f"la tabla «{nombre}» del README perdió sus marcadores <!-- generado:{nombre} -->")
            continue
        generada, errores = generar(coincidencia[2])
        problemas += errores
        if errores or generada == coincidencia[2]:
            continue
        if regenerar:
            texto = texto[: coincidencia.start(2)] + generada + texto[coincidencia.end(2) :]
        else:
            problemas.append(f"la tabla «{nombre}» del README no coincide con roles.json; ejecuta --regenerar")
    if regenerar and texto != original:
        escribir(readme, texto)
    return problemas


def verificar_frontmatter_agentes(raiz: Path) -> list[str]:
    """Revisa también los agentes de las librerías, estén o no elegidas."""
    agentes, _ = fuentes(raiz)
    todos = {n: (meta, raiz / ".agents" / f"{n}.agent.md") for n, meta in agentes.items()}
    todos.update({n: (meta, ruta) for (t, n), (_, ruta, meta) in fuentes_de_libreria(raiz).items() if t == "agente"})
    return [
        f"frontmatter de {ruta.relative_to(raiz).as_posix()} con campos extra: "
        f"{', '.join(sorted(set(meta) - PERMITIDOS_AGENTE))}"
        for meta, ruta in todos.values()
        if set(meta) - PERMITIDOS_AGENTE
    ]


# Dueños de las compuertas (fuera de `roles.json`) y adaptadores generados: no cuentan como copias.
DUENO_COMPUERTAS = ".agents/skills/sdlc-tdd/SKILL.md"
DUENOS_COMPUERTAS = {DUENO_COMPUERTAS, "guides/inventario-reglas.md"}
ADAPTADORES = {".claude", ".github"}


def normalizar_regla(texto: str) -> str:
    """Minúsculas, sin marcas Markdown ni puntuación final, espacios colapsados."""
    return re.sub(r"\s+", " ", re.sub(r"[`*_]", "", texto).lower()).strip(" .")


def verificar_reglas_duplicadas(raiz: Path) -> list[str]:
    """Falla si el texto de una compuerta de `roles.json` no está literal en su dueño (`sdlc-tdd`) o se repite
    en otro Markdown. Solo detecta copias literales (normalizadas), no paráfrasis."""
    ruta = raiz / "roles.json"
    if not ruta.exists():
        return []
    try:
        compuertas = json.loads(ruta.read_text(encoding="utf-8-sig")).get("compuertas", [])
        reglas = {c["id"]: normalizar_regla(c["texto"]) for c in compuertas}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return ["roles.json no se puede leer o `compuertas` no es válido: no se buscan reglas duplicadas"]
    dueno = raiz / DUENO_COMPUERTAS
    texto_dueno = normalizar_regla(dueno.read_text(encoding="utf-8")) if dueno.exists() else ""
    problemas = [
        f"la compuerta '{id_}' de roles.json no aparece literal en {DUENO_COMPUERTAS}; alinea los textos"
        for id_, regla in reglas.items()
        if regla and regla not in texto_dueno
    ]
    for md in sorted(raiz.rglob("*.md")):
        relativa = md.relative_to(raiz)
        if (EXCLUIDOS | ADAPTADORES) & set(relativa.parts) or relativa.as_posix() in DUENOS_COMPUERTAS:
            continue
        texto = normalizar_regla(md.read_text(encoding="utf-8"))
        problemas += [
            f"la compuerta '{id_}' se repite en {relativa.as_posix()}; enlaza a sdlc-tdd"
            for id_, regla in reglas.items()
            if regla and regla in texto
        ]
    return problemas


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
    parser.add_argument("--raiz", type=Path, default=RAIZ_FABRICA)
    parser.add_argument("--regenerar", action="store_true", help="reescribe los adaptadores desde las fuentes")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
    raiz = args.raiz.resolve()

    problemas = (
        verificar_adaptadores(raiz, args.regenerar)
        + verificar_hooks(raiz, args.regenerar)
        + verificar_readme(raiz)
        + verificar_tabla_agentes(raiz)
        + verificar_tablas_generadas(raiz, args.regenerar)
        + verificar_frontmatter_agentes(raiz)
        + verificar_reglas_duplicadas(raiz)
        + verificar_enlaces(raiz)
    )
    if problemas:
        print(f"{len(problemas)} problema(s):")
        for p in problemas:
            print(f"- {p}")
        return 1
    print("Sin problemas de sincronía.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
