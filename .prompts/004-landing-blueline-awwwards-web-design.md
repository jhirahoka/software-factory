# Prompt replicable: 004 Landing BlueLine (awwwards-web-design)

Pega este encargo al orquestador para repetir el requerimiento.

nuevo requisito:

- Landing page en español y con un nombre de empresa BlueLine, para una empresa que vende servicios de una fábrica de software agentica con 4 estaciones: Requerimiento, Codificación, Aprobación y Despliegue.
- Evita el estilo editorial.
- Debe haber un Hero.
- Al terminar de aclarar el requerimiento guarda una copia para replicarlo en .prompts
- Puedes usar fotos o imágenes donde quieras. Para pedir las fotos puedes abrir paneles con copilot en autopilot y allow-all en paralelo y solicitar su creacion (una por panel, borra el contexto para cada foto).
- El diseñador puede tomar decisiones por su cuenta en cuanto al diseño.
- No uses el skill `diseno-frontend`.
- Sé disruptivo y ambicioso.
- Puedes usar three.js y motion graphics.
- Dark mode por defecto.
- Al terminar corre el servidor y muéstrame el resultado en Chrome.

## Aclaraciones adoptadas

- HTML+CSS+JS estáticos con three.js, sin framework; servidor local simple.
- Secciones completas: navbar, Hero, 4 estaciones, beneficios, prueba social provisional, FAQ, CTA final, footer.
- CTA con `mailto:` o ancla, sin backend.
- Copy provisional profesional-cercano, sin cifras ni clientes reales.
- Imágenes: Hero obligatorio; el resto lo decide el diseñador (Copilot, una por panel, contexto limpio).
- Accesibilidad básica, `prefers-reduced-motion`, fallback sin WebGL; verificado en 375 y 1366 px.
- Fuera de alcance: backend, CMS, analítica, multi-idioma, hosting productivo.
- Librería de diseño: `awwwards-web-design` (`design.library`).
- Aprobar todo hasta hacer commit (con excepción de aclaraciones).

Especificación completa: `.specs/awwwards-web-design-proto-design/001-landing-blueline/spec.md`.
