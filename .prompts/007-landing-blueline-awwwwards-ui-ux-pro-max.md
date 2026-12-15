# Prompt replicable: 007 Landing BlueLine (awwwwards + ui-ux-pro-max)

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
- Botones «Hablemos», «Cuéntanos tu idea» y «Escribir a BlueLine» sin `mailto:` y sin acción; el único contacto es el enlace `mailto:hola@blueline.example` (provisional) del footer. Sin backend.
- Distintivo de alerta «Prueba de diseño» fijo en la esquina superior derecha durante todo el recorrido, sin tapar la navegación.
- En escritorio, un objeto 3D (gota de metal líquido) nace en el Hero y baja con el scroll hasta la estación 1, aunque cruce el título de la sección; no sustituirlo por un fundido.
- Fuentes alojadas en el proyecto, sin CDN.
- Copy provisional profesional-cercano, sin cifras ni clientes reales.
- Imágenes: Hero obligatorio; el resto lo decide el diseñador (Copilot, una por panel, contexto limpio).
- Accesibilidad básica, `prefers-reduced-motion`, fallback sin WebGL; verificado en 375 y 1366 px.
- Fuera de alcance: backend, CMS, analítica, multi-idioma, hosting productivo.
- Librería de diseño: `ui-ux-pro-max` (`design.library`).
- Aprobar todo hasta hacer commit, incluidos los paneles de Copilot (con excepción de aclaraciones).
- Puedes leer otras carpetas de `.specs`, `.prompts` o proyectos hermanos.

Especificación completa: `.specs/blueline/001-landing-blueline/spec.md`.
