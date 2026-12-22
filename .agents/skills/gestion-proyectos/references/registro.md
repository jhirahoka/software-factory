# Plantilla y registro

Usa `<factory-root>\templates\project.json` y conserva todos los campos.

| Campo | Obligatorio | Regla |
|---|---:|---|
| `name` | Sí | Identificador concreto |
| `description` | No | Descripción |
| `technologies` | No | Tecnologías |
| `specs` | No | Lista de especificaciones existentes; `[]` cuando no hay requisitos |
| `path` | Sí | Ruta desde la raíz |

Los registros antiguos que aún tienen el campo heredado de la plantilla anterior se admiten sin avisos ni errores; ese campo se ignora en cualquier valor y no se elimina.

El `projects.json` versionado va vacío (`[]`): el registro es local. En cada clon se ejecuta una vez `git update-index --skip-worktree projects.json` y nunca se sube un registro con proyectos.

Cada entrada de `specs` representa una especificación existente, no la carpeta contenedora, y tiene la forma `{"path": ".specs/<nombre-proyecto>/NNN-nombre-requerimiento/spec.md", "state": "Aclaración"}`. La ruta es relativa a la raíz de la fábrica y `state` debe ser exactamente un título de fase SDLC del [README](../../../../README.md#flujo-sdlc-con-tdd), sin su prefijo numérico.

DevOps mantiene las entradas y su fase real con evidencia, sin alterar las compuertas ni inventar fases.

## Proyecto de cada petición

Esta es la única regla que identifica el proyecto de una petición; el resto de documentos la enlazan.

- **Identificado:** un único proyecto de `projects.json` nombrado por `name` o por `path` en la petición o, si esta no nombra ninguno, en la conversación. Se usa sin preguntar y sus especificaciones van en `.specs\<name>\`.
- **Cambio de proyecto:** si la petición nombra otro proyecto, ese pasa a ser el de la petición. No se modifica `projects.json` para alternar entre proyectos.
- **Ninguno o varios candidatos:** pregunta con `ask user` antes de escribir archivos, delegar u operar sobre un proyecto. Un agente delegado no pregunta: devuelve la pregunta a quien lo llamó.
- **La fábrica no es un proyecto registrado:** si la petición habla de ella, pregunta. Solo con la confirmación del usuario, sus especificaciones van en `.specs\factory\`.
- **Encargos:** cada encargo a un agente indica el proyecto identificado, su `path` y, si hay requerimiento, la carpeta absoluta de su especificación.

## Escribir el registro

Al escribir `projects.json` (alta de proyecto, `specs` o fase):

1. Relee el archivo justo antes de escribir.
2. Modifica solo la entrada del proyecto en curso o añade la nueva.
3. Deja las demás entradas como estaban al releerlas.

No hay bloqueo: dos escrituras exactamente simultáneas pueden perder cambios.

## Registrar

1. Si falta `name` o `path`, consulta y espera ambos.
2. Verifica el repositorio local sin modificarlo.
3. Si no existe Git, solicita autorización para crearlo. Si se rechaza o falla la creación, no registres el proyecto.
4. Registra con la plantilla; no se requiere ni se solicita un repositorio remoto.

## Alta desde la app

La app de la fábrica puede registrar un proyecto y crear su repositorio sin delegar en `devops`, siempre con confirmación del usuario. `path` es absoluto si la carpeta está en otra unidad.

## Crear un repositorio nuevo

1. Inicializa Gitflow con las ramas locales `master` y `develop`, y deja `develop` activa.
2. Crea `README.md` con el nombre y la descripción disponible solo si no existe; nunca lo sobrescribas.
3. Crea el commit inicial según las [confirmaciones](../../flujos-git/references/confirmaciones.md).
