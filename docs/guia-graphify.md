# Guía de graphify (Windows, PowerShell y Copilot CLI)

graphify convierte una carpeta de código y documentos en un grafo de conocimiento consultable. En esta fábrica genera `graphify-out\` (`GRAPH_REPORT.md`, `graph.html`, `graph.json`), carpeta que no se versiona (`/graphify-out/` en `.gitignore`). Responsable de esta guía: `devops` (documentación operativa).

> **Alcance de la verificación.** Esta guía se redactó sin instalar ni ejecutar nada que modifique el equipo. Lo que se comprobó: la ayuda del paquete ya instalado (`python -m graphify --help`), `pip show graphifyy`, la skill instalada y sus referencias, el código del paquete (solo lectura) y que las páginas públicas respondan. Los comandos marcados con **(no ejecutado)** se toman de esas fuentes, pero no se probaron aquí. Los números de versión son los de este equipo el 2026-12-06.

## 1. Dos cosas distintas: paquete y skill

| | Paquete Python | Skill de Copilot CLI |
|---|---|---|
| Qué es | El paquete **`graphifyy`** (con dos «y») de PyPI. Aporta el comando de shell `graphify` y el módulo `python -m graphify`. | Un `SKILL.md` con sus referencias, copiado a `C:\Users\<usuario>\.copilot\skills\graphify\`. Habilita `/graphify` dentro de Copilot CLI. |
| Se instala con | `pip` (o `uv tool` / `pipx`) | `graphify copilot install` **(no ejecutado)** |
| Se usa desde | PowerShell: `graphify ...` | Copilot CLI: `/graphify ...` |
| Estado en este equipo | `graphifyy` 0.9.122 instalado; el comando `graphify` **no está en el `PATH`** de esta sesión, pero `python -m graphify` funciona. | Skill 0.9.123 presente en `C:\Users\AMD Ryzen 9\.copilot\skills\graphify\`. |

La skill necesita el paquete: para construir el grafo, sus pasos ejecutan el módulo Python `graphify`. Instalar solo la skill no basta, e instalar solo el paquete no habilita `/graphify`.

## 2. Prerrequisitos

- Windows con PowerShell (comandos de esta guía válidos en Windows PowerShell 5.1 y PowerShell 7).
- Python 3 con `pip`. Aquí: Python 3.13.14. La versión mínima admitida no se verificó; consúltala en la [página de PyPI](https://pypi.org/project/graphifyy/).
- Copilot CLI, solo si vas a usar `/graphify`.
- Opcional: `uv` o `pipx`. La skill los prefiere si existen; en este equipo no hay `uv` en el `PATH`.
- Ninguna clave de API para indexar código. Ver [sección 8](#8-riesgos-de-contenido-confidencial) para documentos e imágenes.

## 3. Instalación

### 3.1 Paquete Python

```powershell
python -m pip install graphifyy
```

La skill instalada usa esta misma forma (`pip install graphifyy`) como respaldo cuando no hay `uv`. **(no ejecutado: ya está instalado)**

Para actualizar, el propio paquete lo sugiere en su aviso:

```powershell
python -m pip install -U graphifyy
```

**(no ejecutado)** PyPI lista 0.9.127 como la última versión (consulta con `python -m pip index versions graphifyy`).

> **Aviso observado hoy:** la skill instalada es 0.9.123 y el paquete 0.9.122. Cada comando `graphify` imprime: *«skill is from graphify 0.9.123, but the package is 0.9.122 (older). Upgrade the package … running 'graphify install' would downgrade the skill»*. Por eso, **actualiza el paquete antes de reinstalar la skill** y no ejecutes `graphify install` mientras el paquete sea más antiguo. El aviso se imprime por `stderr`; en PowerShell 5.1 puede mostrarse como `NativeCommandError` aunque el comando funcione.

### 3.2 Comando `graphify` en el PATH

Si `graphify` no se reconoce, usa el módulo, que equivale (comprobado con `--help`):

```powershell
python -m graphify --help
```

Para usar `graphify` a secas, añade al `PATH` la carpeta `Scripts` de tu instalación de Python (con `pip` de usuario, en `...\LocalCache\local-packages\Python313\Scripts`; la ruta exacta no se verificó aquí).

### 3.3 Skill para Copilot CLI

```powershell
graphify copilot install        # copia la skill a ~/.copilot/skills
graphify copilot uninstall      # la elimina
```

**(no ejecutado)** Ambas líneas figuran en la ayuda del paquete (`copilot install: copy graphify skill to ~/.copilot/skills (GitHub Copilot CLI)`). Existe también `graphify install --platform copilot`. Tras instalar, abre una sesión nueva de Copilot CLI para que cargue la skill.

> No uses `graphify claude install` en este repositorio: según la referencia `hooks.md` de la skill escribe una sección en `CLAUDE.md`, archivo que gestiona agenttrail (ver [guía de agenttrail](guia-agenttrail.md)).

## 4. Verificación

```powershell
python -m pip show graphifyy                 # versión instalada
python -m graphify --help                    # lista de comandos
Test-Path "$env:USERPROFILE\.copilot\skills\graphify\SKILL.md"   # True si la skill está instalada
```

En Copilot CLI, `/graphify --help` imprime el bloque *Usage* de la skill y no ejecuta nada más (así lo define `SKILL.md`).

## 5. `/graphify` frente a `graphify`

| | `/graphify …` (Copilot CLI) | `graphify …` (PowerShell) |
|---|---|---|
| Qué es | La skill: el agente ejecuta un flujo de pasos (detectar, extraer, construir, informar). | El CLI del paquete: una orden concreta y determinista. |
| Construir el grafo | `/graphify` o `/graphify <ruta>` | No hay equivalente directo: usa `graphify extract <ruta>` (extracción completa) o `graphify update <ruta>` (solo código). |
| Actualizar | `/graphify <ruta> --update` (también documentos) | `graphify update <ruta>` (solo código, sin LLM) |
| Consultar | `/graphify query "…"`, `/graphify path "A" "B"`, `/graphify explain "X"` | `graphify query "…"`, `graphify path "A" "B"`, `graphify explain "X"` |
| Reglas | Con `graphify-out\graph.json` presente, una pregunta en lenguaje natural se responde consultando el grafo sin reconstruirlo. | Lee `graphify-out\graph.json` (opción `--graph` para otra ruta). |

La barra inicial es lo que distingue el comando de la skill. `/graphify` no se escribe en PowerShell, y `graphify` sin barra no se escribe en Copilot CLI como comando de chat.

## 6. Primeros pasos

Desde la raíz de la fábrica (`C:\Users\AMD Ryzen 9\Development\project-factory\factory`).

1. **Prepara las exclusiones** antes de indexar ([sección 7](#7-exclusiones)).
2. **Construye el grafo** en Copilot CLI:

   ```text
   /graphify
   ```

   Sin ruta usa el directorio actual (`.`). Para un repositorio de solo código basta el análisis local; esta fábrica contiene sobre todo Markdown, así que habrá extracción semántica (ver [sección 8](#8-riesgos-de-contenido-confidencial)). El costo en tiempo y tokens crece con los documentos.

3. **Salida esperada** (según `SKILL.md`; los números dependen del repositorio):
   - Un resumen del corpus (`Corpus: X files · ~Y words`) con los archivos detectados por tipo.
   - Si hay archivos descartados por sensibles, su número y nombres (`skipped_sensitive`).
   - En `graphify-out\`: `graph.json`, `graph.html`, `GRAPH_REPORT.md` (con sus *God Nodes*, comunidades y conexiones inesperadas), `manifest.json` y `cost.json`; además `cache\` y ficheros auxiliares ocultos (`.graphify_python`, `.graphify_root`).
   - Aviso si `graphify-out\` no está ignorado por Git (aquí sí lo está).

   Estado observado en esta fábrica: `graphify-out\` ya existe con esos archivos; `cost.json` registra una ejecución del 2026-12-06 con 16 archivos y 0 tokens de entrada y salida.

4. **Abre el resultado**: lee `graphify-out\GRAPH_REPORT.md` o abre `graphify-out\graph.html` en el navegador.

## 7. Consulta y actualización

Consulta (requiere `graphify-out\graph.json`):

```powershell
python -m graphify query "¿qué agentes intervienen en el despliegue?"
python -m graphify query "..." --dfs --budget 1500      # seguir un camino; limitar a 1500 tokens
python -m graphify path "devops" "orquestador"          # camino más corto entre dos nodos
python -m graphify explain "devops"                     # explicación de un nodo y sus vecinos
python -m graphify god-nodes --top 10                   # nodos más conectados
```

Los nombres de nodo de los ejemplos son ilustrativos: usa los que aparecen en `GRAPH_REPORT.md`. `query`, `path` y `explain` terminan con código 0 si responden, 3 si el nombre es ambiguo (lista candidatos) y 4 si no hay coincidencia. Opciones de `query` (de la ayuda): `--dfs`, `--budget N` (2000 por defecto), `--depth N` (1–6, 2 por defecto), `--seed X`, `--graph <ruta>`. En PowerShell usa comillas dobles para las preguntas.

Actualización tras cambios:

| Cambio | Cómo |
|---|---|
| Solo código | `python -m graphify update .` (sin LLM; con `--force` si el grafo debe reducirse tras borrar código) |
| Documentos, imágenes o mezcla | `/graphify . --update` en Copilot CLI (solo reextrae lo nuevo o modificado) |
| Reagrupar comunidades | `python -m graphify cluster-only .` |
| Reconstrucción total | `/graphify . --force` |

Las órdenes anteriores se listan en la ayuda del paquete y en `SKILL.md`; ninguna se ejecutó para esta guía. Según la referencia `update.md`, `--update` y `graphify update` pueden refrescar el grafo; el `graph.json` no se reduce salvo con `--force`.

**Hook opcional** (`graphify hook install` / `status` / `uninstall`, según `hooks.md`): reconstruye el grafo tras cada commit, pero ignora los cambios en documentos. Escribe en `.git\hooks` y actúa en cada commit, por lo que requiere decisión explícita del usuario; no se instaló.

## 8. Exclusiones

- graphify respeta por defecto `.gitignore` (`--no-gitignore` en `graphify extract` lo desactiva).
- Un archivo **`.graphifyignore`** (sintaxis de `.gitignore`) excluye rutas adicionales. Según el código del paquete, se lee por directorio y solo puede **excluir más**: no reincluye lo que `.gitignore` ya excluyó.
- La carpeta de salida `graphify-out\` queda fuera del análisis.
- graphify omite por nombre archivos que parecen secretos: `.env*` (salvo plantillas `.example`, `.sample`, `.template`, `.dist`), `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.crt`, claves SSH (`id_rsa`…), `.npmrc`, `.pypirc`, `.netrc`, `.git-credentials` y nombres con palabras como *secret* o *token*. Revisa la lista `skipped_sensitive` del resumen para detectar falsos positivos.

Esa omisión es solo por nombre y no es una garantía: un secreto dentro de un archivo con otro nombre se indexaría. Excluye lo que no deba indexarse en `.graphifyignore` antes de la primera ejecución.

## 9. Riesgos de contenido confidencial

- **Código:** se extrae con análisis estático local, sin LLM ni clave de API (`SKILL.md`; la web oficial lo describe como «fully on-device» para el motor de código abierto).
- **Documentos, artículos e imágenes (como los `.md` de esta fábrica):** la extracción semántica envía su contenido a un modelo. Según `SKILL.md`: con `GEMINI_API_KEY` o `GOOGLE_API_KEY` definida usa Gemini (el contenido sale a ese proveedor); sin ellas, el modelo de la sesión de Copilot lee los archivos (el contenido sigue la política de tu sesión de Copilot). `graphify extract` admite además otros `--backend` (`claude`, `openai`, `kimi`, `deepseek`, `ollama`), según qué clave esté definida. Define las variables solo si aceptas ese destino.
- `graphify add <url>` descarga una URL a `.\raw` y actualiza el grafo; `--neo4j-push` y `--falkordb-push` envían el grafo a una base de datos: úsalos solo con destinos aprobados. Los URI con credenciales no deben pegarse en el chat ni en commits.
- `graphify-out\graph.json`, `GRAPH_REPORT.md` y `graph.html` contienen nombres, rutas y resúmenes de tu contenido: no los publiques ni los subas a Git (aquí `/graphify-out/` está en `.gitignore`).
- No guardes claves en el repositorio ni en `graphify-out\`.

## 10. Reversión

- Borrar el grafo: eliminar `graphify-out\` (se regenera con `/graphify`). `graphify uninstall --purge` también lo borra, pero retira graphify de **todas** las plataformas detectadas: no lo uses para una limpieza parcial.
- Quitar la skill: `graphify copilot uninstall` **(no ejecutado)**.
- Quitar el paquete: `python -m pip uninstall graphifyy` **(no ejecutado)**.
- Quitar el hook, si se instaló: `graphify hook uninstall`.

## Fuentes

- Sitio oficial: <https://graphify.com> (respondió 200).
- Paquete en PyPI: <https://pypi.org/project/graphifyy/> (respondió 200; última versión 0.9.127 según `pip index`).
- Guía de flujos de equipo, citada por la skill: <https://docs.graphify.com/guides/team-workflows> (respondió una redirección 308 que no se siguió; su contenido no se contrastó).
- Skill instalada: `C:\Users\AMD Ryzen 9\.copilot\skills\graphify\SKILL.md` y `references\` (`hooks.md`, `update.md`, `query.md`, `exports.md`).
- Ayuda del CLI: `python -m graphify --help`, versión 0.9.122.
- Contexto de la fábrica: [README.md](../README.md#requisitos-y-herramientas).
