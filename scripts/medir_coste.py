"""Mide el consumo de tokens por agente y fase a partir de los registros de cada CLI.

Solo lee cifras de uso y metadatos; no muestra texto de las conversaciones.
Con --reporte crea `evidencias/coste.md` en la carpeta del requerimiento.
Uso: python scripts/medir_coste.py [--raiz CARPETA] [--desde AAAA-MM-DD] [--hasta AAAA-MM-DD]
     [--reporte CARPETA_REQUERIMIENTO]
"""

import argparse
import json
import os
import re
import subprocess
import sys
from collections import namedtuple
from datetime import datetime
from pathlib import Path

PRINCIPAL = "sesión principal"
PLANTILLA = Path(__file__).resolve().parents[1] / "templates" / "reporte.md"
RAIZ = Path(__file__).resolve().parents[1]
# Las fases de cada rol salen de `roles.json`, que es su única fuente.
sys.path.insert(0, str(RAIZ / ".hooks"))
sys.dont_write_bytecode = True

from comun import catalogo_roles  # noqa: E402


def formatear_fases(fases: list[int]) -> str:
    """Enteros consecutivos como `a-b`, grupos separados por `, `: [8, 10, 11] -> "8, 10-11"."""
    grupos: list[list[int]] = []
    for fase in sorted(fases):
        if grupos and fase == grupos[-1][-1] + 1:
            grupos[-1].append(fase)
        else:
            grupos.append([fase])
    return ", ".join(str(g[0]) if len(g) == 1 else f"{g[0]}-{g[-1]}" for g in grupos)


def fases_de_catalogo(raiz: Path) -> dict[str, str]:
    """Fases de cada rol (sin el orquestador) según `raiz/roles.json`; termina si el catálogo no es válido."""
    roles = catalogo_roles(raiz).get("roles")
    if not roles:
        sys.exit("roles.json no se puede leer o no tiene la forma esperada: no se pueden calcular las fases.")
    return {rol: formatear_fases(datos["fases"]) for rol, datos in roles.items() if rol != "orquestador"}


FASES = fases_de_catalogo(RAIZ)
Registro = namedtuple(
    "Registro", "agente modelo entrada cache_lectura cache_escritura salida nano_aiu"
)


def slug_claude(raiz: Path) -> str:
    """Nombre de la carpeta en la que Claude Code guarda las sesiones de `raiz`."""
    return re.sub(r"[^A-Za-z0-9]", "-", str(raiz))


SIEMPRE = ("", "9999-99-99")


def en_intervalo(evento: dict, intervalo: tuple) -> bool:
    """Compara el día (UTC) del evento con el intervalo, extremos incluidos."""
    desde, hasta = intervalo
    return desde <= evento.get("timestamp", "")[:10] <= hasta


def eventos(ruta: Path):
    with ruta.open(encoding="utf-8", errors="replace") as archivo:
        for linea in archivo:
            try:
                yield json.loads(linea)
            except json.JSONDecodeError:
                continue  # Una sesión viva puede dejar la última línea a medias.


def _mensajes_claude(ruta: Path, agente: str, vistos: set, intervalo: tuple = SIEMPRE):
    usos = {}
    for evento in eventos(ruta):
        if evento.get("type") == "agent-setting":
            agente = evento.get("agentSetting") or agente
        elif evento.get("type") == "assistant" and en_intervalo(evento, intervalo):
            mensaje = evento.get("message", {})
            if mensaje.get("usage") and mensaje.get("model") != "<synthetic>":
                usos[mensaje.get("id")] = mensaje  # El último trozo trae el total.
    for ident, mensaje in usos.items():
        if ident in vistos:
            continue
        vistos.add(ident)
        uso = mensaje["usage"]
        yield Registro(
            agente,
            mensaje.get("model", "?"),
            uso.get("input_tokens", 0),
            uso.get("cache_read_input_tokens", 0),
            uso.get("cache_creation_input_tokens", 0),
            uso.get("output_tokens", 0),
            0,
        )


def _rol_subagente(ruta: Path) -> str:
    try:
        meta = json.loads(ruta.with_suffix(".meta.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return "desconocido"
    return meta.get("agentType") or "desconocido"


def leer_claude(carpeta: Path, raiz: Path, intervalo: tuple = SIEMPRE) -> list:
    proyecto = carpeta / slug_claude(raiz)
    vistos, registros = set(), []
    # Primero las sesiones: un `fork` repite los mensajes de la que lo abrió.
    for ruta in sorted(proyecto.glob("*.jsonl")):
        registros.extend(_mensajes_claude(ruta, PRINCIPAL, vistos, intervalo))
    for ruta in sorted(proyecto.glob("*/subagents/**/agent-*.jsonl")):
        rol = _rol_subagente(ruta)
        registros.extend(_mensajes_claude(ruta, rol, vistos, intervalo))
    return registros


def _dentro(ruta: str, raiz: Path) -> bool:
    hija, base = os.path.normcase(ruta), os.path.normcase(str(raiz))
    return hija == base or hija.startswith(base + os.sep)


def _registros_copilot(ruta: Path, raiz: Path, vistos: set, intervalo: tuple):
    """Un registro por llamada al modelo: existe aunque la sesión no se haya cerrado."""
    rol, subagentes = PRINCIPAL, {}
    for numero, evento in enumerate(eventos(ruta)):
        tipo, datos = evento.get("type"), evento.get("data", {})
        ident = evento.get("agentId")
        if numero == 0:
            cwd = datos.get("context", {}).get("cwd")
            if tipo != "session.start" or not cwd or not _dentro(cwd, raiz):
                return
        elif tipo == "subagent.started":
            subagentes[ident] = datos.get("agentName")
        elif tipo == "subagent.selected" and not ident:
            rol = datos.get("agentName") or PRINCIPAL
        elif tipo == "subagent.deselected" and not ident:
            rol = PRINCIPAL
        elif tipo == "session.usage_record" and en_intervalo(evento, intervalo):
            uso = datos.get("usage", {})
            cuenta = uso.get("accounting", {})
            clave = (cuenta.get("sourceSessionId"), cuenta.get("usageId") or evento.get("id"))
            if clave in vistos:
                continue
            vistos.add(clave)
            lectura = uso.get("cacheReadTokens", 0)
            escritura = uso.get("cacheWriteTokens", 0)
            yield Registro(
                subagentes.get(ident) or "desconocido" if ident else rol,
                uso.get("model", "?"),
                # `inputTokens` de Copilot incluye la caché.
                max(uso.get("inputTokens", 0) - lectura - escritura, 0),
                lectura,
                escritura,
                uso.get("outputTokens", 0),
                (uso.get("copilotUsage") or {}).get("totalNanoAiu", 0),
            )


def leer_copilot(carpeta: Path, raiz: Path, intervalo: tuple = SIEMPRE) -> list:
    vistos, registros = set(), []
    for ruta in sorted(carpeta.glob("*/events.jsonl")):
        registros.extend(_registros_copilot(ruta, raiz, vistos, intervalo))
    return registros


def plan_aic():
    """AIC mensuales del plan de Copilot, o None. La consulta de `gh` no está documentada."""
    try:
        respuesta = subprocess.run(
            ["gh", "api", "copilot_internal/user"],
            capture_output=True,
            encoding="utf-8",
            timeout=15,
            check=True,
        )
        cuotas = json.loads(respuesta.stdout)["quota_snapshots"]
        plan = cuotas["premium_interactions"]["entitlement"]
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        return None
    return plan if isinstance(plan, (int, float)) and plan > 0 else None


def filas_aic(registros: list, plan) -> str:
    """Filas de AIC por agente y modelo, con su porcentaje del plan y el total."""
    grupos = {}
    for r in registros:
        clave = (r.agente, r.modelo)
        grupos[clave] = grupos.get(clave, 0) + r.nano_aiu / 1e9

    def porcentaje(aic):
        return f"{100 * aic / plan:.2f} %" if plan else "—"

    lineas = [
        f"| {agente} | {aic:.2f} | {porcentaje(aic)} | {modelo} |"
        for (agente, modelo), aic in sorted(grupos.items(), key=lambda g: -g[1])
    ]
    total = sum(grupos.values())
    lineas.append(f"| **Total** | **{total:.2f}** | **{porcentaje(total)}** | — |")
    return "\n".join(lineas)


def crear_reporte(requisito: Path, claude: list, copilot: list, intervalo: tuple) -> None:
    """Escribe la evidencia de coste una sola vez: las evidencias no se modifican."""
    destino = requisito / "evidencias" / "coste.md"
    if destino.exists():
        print(f"Ya existe, no se modifica: {destino}")
        return
    plan = plan_aic()
    desde, hasta = intervalo
    texto = PLANTILLA.read_text(encoding="utf-8").format(
        momento=datetime.now().astimezone().strftime("%Y-%m-%d %H:%M (UTC%z)"),
        desde=desde or "el inicio de los registros",
        hasta=hasta if hasta != SIEMPRE[1] else "la consulta",
        plan=f"{plan:.0f} AIC" if plan else "no disponible",
        filas=filas_aic(copilot, plan),
        claude=tabla(claude, con_aiu=False),
    )
    destino.parent.mkdir(exist_ok=True)
    with destino.open("x", encoding="utf-8") as archivo:
        archivo.write(texto)
    print(f"Creado: {destino}")


def tabla(registros: list, con_aiu: bool) -> str:
    """Tabla en Markdown. El porcentaje es de AIC si lo hay; si no, de tokens."""
    if not registros:
        return "Sin datos."
    grupos = {}
    for r in registros:
        suma = grupos.setdefault((r.agente, r.modelo), [0] * 5)
        for i, valor in enumerate(r[2:]):
            suma[i] += valor

    def peso(suma):
        return suma[4] if con_aiu else sum(suma[:4])

    total = [sum(columna) for columna in zip(*grupos.values())]

    def fila(agente, fase, modelo, suma):
        celdas = [agente, fase, modelo, *(f"{v:,.0f}".replace(",", " ") for v in suma[:4])]
        if con_aiu:
            celdas.append(f"{suma[4] / 1e9:.2f}")
        celdas.append(f"{100 * peso(suma) / (peso(total) or 1):.1f} %")
        return "| " + " | ".join(celdas) + " |"

    titulos = ["Agente", "Fase", "Modelo", "Entrada", "Caché leída", "Caché escrita", "Salida"]
    titulos += ["AIC", "% AIC"] if con_aiu else ["% tokens"]
    lineas = ["| " + " | ".join(titulos) + " |", "|---|---|---|" + "---:|" * (len(titulos) - 3)]
    for (agente, modelo), suma in sorted(grupos.items(), key=lambda g: -peso(g[1])):
        lineas.append(fila(agente, FASES.get(agente, "—"), modelo, suma))
    lineas.append(fila("**Total**", "—", "—", total))
    return "\n".join(lineas)


def main(argumentos=None) -> None:
    hogar = Path.home()
    analizador = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analizador.add_argument("--raiz", type=Path, default=Path(__file__).resolve().parents[1])
    analizador.add_argument("--claude", type=Path, default=hogar / ".claude" / "projects")
    analizador.add_argument("--copilot", type=Path, default=hogar / ".copilot" / "session-state")
    analizador.add_argument("--desde", default=SIEMPRE[0], help="día inicial, AAAA-MM-DD (UTC)")
    analizador.add_argument("--hasta", default=SIEMPRE[1], help="día final, AAAA-MM-DD (UTC)")
    analizador.add_argument("--reporte", type=Path, help="carpeta del requerimiento")
    opciones = analizador.parse_args(argumentos)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    if opciones.reporte and not (opciones.reporte / "spec.md").is_file():
        analizador.error(f"no es una carpeta de requerimiento (sin spec.md): {opciones.reporte}")
    intervalo = (opciones.desde, opciones.hasta)
    claude = leer_claude(opciones.claude, opciones.raiz, intervalo)
    copilot = leer_copilot(opciones.copilot, opciones.raiz, intervalo)
    if opciones.reporte:
        crear_reporte(opciones.reporte, claude, copilot, intervalo)
        return
    print("## Claude Code (tokens)\n")
    print(tabla(claude, con_aiu=False))
    print("\n## GitHub Copilot (tokens y AIC)\n")
    print(tabla(copilot, con_aiu=True))


if __name__ == "__main__":
    main()
