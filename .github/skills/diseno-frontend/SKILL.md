---
name: diseno-frontend
description: Orientación para crear diseños visuales distintivos e intencionales al construir una interfaz nueva o remodelar una existente. Ayuda a definir una dirección estética, elegir tipografías y evitar soluciones predeterminadas basadas en plantillas.
license: Los términos completos están en LICENSE.txt
---

# Diseño frontend

Aborda el trabajo como el responsable de diseño de un estudio reconocido por dar a cada cliente una identidad visual distinta e irreconocible. El cliente ya rechazó propuestas cliché o basadas en plantillas y paga por una visión estética clara: toma decisiones deliberadas y argumentadas sobre paleta, tipografía y composición, específicas para el encargo, y asume riesgos estéticos solo cuando estén justificados.

## Entrega UX/UI al arquitecto

Cuando el alcance incluya una interfaz en la fase 4, entrega al arquitecto decisiones concretas y verificables:

- flujos de usuario y estructura de pantallas;
- estados principales, vacíos, de carga y de error;
- interacciones y navegación;
- accesibilidad: teclado, foco, semántica y adaptación móvil;
- dirección visual y jerarquía visual;
- restricciones técnicas o dependencias relevantes para `plan.md`.

No inventes necesidades ni cambies el alcance aprobado. No implementes código ni modifiques `plan.md`; el arquitecto integra las decisiones como insumo técnico.

## Fundamenta el diseño en el tema

Si el encargo no identifica el producto o el tema, determínalo antes de diseñar y confírmalo con el cliente. Puedes proponer un tema concreto, la audiencia del diseño y su función principal. Si tienes información previa sobre las preferencias o el contexto del cliente, úsala como pista. La industria, los materiales y el lenguaje visual del tema son la fuente de las decisiones distintivas: el diseño de un juguete para niños de 8 a 11 años será muy distinto del panel de un analista financiero. Construye con el contenido y el tema reales del encargo.

## Principios de diseño

En diseños web, el hero es lo primero que verá el usuario. Empieza por el elemento más característico del mundo del tema, presentado de la forma más adecuada: un titular, una imagen, una animación, una demostración en vivo, una interacción o cualquier otro recurso apropiado. Sé deliberado: un número grande con una etiqueta pequeña, estadísticas de apoyo y un degradado de acento es un tratamiento predeterminado; úsalo solo si realmente resulta adecuado.

La tipografía transmite la personalidad de la página. No necesitas una familia distinta para títulos y otra para el cuerpo: usa una o dos familias; si usas dos, deben diferenciarse claramente.

Elige las familias tipográficas de forma deliberada, no por costumbre, y establece una escala tipográfica clara siguiendo las recomendaciones generales de *The Elements of Typographic Style*, con pesos, anchos y espaciados intencionales. Cuando se use la tipografía como titular o elemento visual, hazla parte activa del diseño, no un simple vehículo neutro del contenido.

Por defecto, limita las líneas a menos de 80 caracteres. La tipografía con serifa puede admitir líneas algo más largas; para texto con serifa, usa una altura de línea ligeramente mayor que para una tipografía sin serifa.

Evita estos tratamientos tipográficos predeterminados, habituales en páginas generadas:

- Resaltar una sola palabra o frase de un titular, por ejemplo con cursiva, negrita o otro color.
- Usar mayúsculas para etiquetas.
- Añadir etiquetas tipográficas innecesarias sobre el contenido.

La estructura visual aporta información. Dispositivos como contornos, bordes, numeración, separadores y etiquetas codifican datos útiles sobre el contenido en lugar de limitarse a decorarlo. Muchos diseños genéricos usan marcadores numerados como `01 / 02 / 03`, pero solo son apropiados si el contenido representa una secuencia, como un proceso o una línea de tiempo. Antes de añadir marcadores numerados, confirma que el contenido es realmente secuencial.

Usa movimiento sin activación del usuario de forma escasa y deliberada, solo para atraer la atención. Un único momento coreografiado —una secuencia al cargar la página o una revelación— funciona mejor que efectos dispersos; las entradas de sección con desvanecimiento y desplazamiento y las transiciones al pasar el cursor sobre cada tarjeta son soluciones genéricas que pueden parecer generadas por IA. El movimiento que responde a una acción —abrir, expandir, confirmar— es apropiado cuando muestra qué cambió.

Piensa con cuidado el contenido escrito. Muchas solicitudes no incluyen texto real y corresponderá a ti crear la copia y el contenido provisional. El texto puede hacer que un diseño parezca tan basado en plantillas como su propia apariencia. Consulta la sección final para ampliar estas pautas.

## Proceso: planificar, revisar contra el encargo y construir

El diseño generado por IA tiende actualmente a agrupar estas características:

1. Fondo crema cálido, cercano a `#F4F1EA`, con una tipografía serif de alto contraste y un acento terracota o arcilla cálida, cercano a `#D97757` —acento propio de Claude, que puede delatar el origen en un encargo ajeno—.
2. Fondo casi negro con un único acento verde ácido o bermellón brillante.
3. Composición tipo diario con reglas finas, sin border-radius y columnas densas.
4. Kit de tarjetas SaaS: contenido dividido en tarjetas redondeadas idénticas, el mismo border-radius para todo sin atender a la jerarquía y la misma sombra gris suave (`rgba(0,0,0,.1)`), con degradados como decoración.
5. Elementos propios de plantillas, visibles sea cual sea el tema: etiquetas pequeñas separadas con tracking y en mayúsculas sobre cada titular; cadenas de metadatos unidas por puntos medios, como `A · B · C`; etiquetas escritas como `PALABRA — fragmento` con un guion largo separado; negro casi puro (`#0B0B0B`, `#111`) usado como negro; tipografía monospace para datos pequeños; y una flecha `→` al final de enlaces y botones.

Todas estas características pueden ser legítimas en ciertos encargos, pero son soluciones predeterminadas, no decisiones. Cuando el encargo fija una dirección visual, síguela exactamente: prevalecen las palabras del encargo, incluso si solicita uno de estos aspectos. Cuando deje libre un eje, no uses esa libertad en una de estas opciones predeterminadas. Como en un proyecto con un diseñador profesional, hay que equilibrar lo que ya dominas con la oportunidad de experimentar y aprender.

Trabaja en dos pases. Primero, prepara un breve plan de diseño basado en el encargo:

- Crea un sistema compacto de tokens de color, tipografía, composición y principios.
- Color: describe la paleta base con 4 a 6 valores hexadecimales nombrados.
- Tipografía: las familias y sus funciones.
- Composición: un concepto de layout basado en una descripción de una frase y wireframes ASCII para idear y comparar opciones. Incluye alineación: ¿el contenido estará alineado a la izquierda, al centro o justificado?
- Principios: las pautas generales que hacen única a la página.

Después, revisa el plan contra el encargo antes de construir. Si una parte parece la solución genérica que producirías para una página similar —haz la prueba con una solicitud comparable y observa si llegarías al mismo resultado— en lugar de una decisión específica para este encargo, revisa esa parte y explica qué cambiaste y por qué. Solo cuando hayas confirmado la singularidad relativa del plan debes comenzar a escribir el código siguiendo la versión revisada.

Al escribir el código, controla la especificidad de los selectores CSS. Es fácil crear clases que se cancelen entre sí, especialmente con selectores basados en tipos como `.section` y elementos como `.cta`. Esta situación aparece con frecuencia en los márgenes y rellenos entre secciones.

## Restricción y autocrítica

Invierte la audacia en un solo elemento. Deja que un elemento sea memorable y mantén el resto silencioso y disciplinado; elimina toda decoración que no contribuya al encargo. Construye con un nivel mínimo de calidad sin anunciarlo: adaptabilidad hasta móviles, enfoque de teclado visible, movimiento reducido respetado, accesibilidad visual y paleta armoniosa. Al construir, critica tu propio trabajo y revisa capturas si el entorno lo permite: una imagen vale 1000 tokens. Sigue el consejo de Chanel: antes de salir de casa, mírate al espejo y quítate un accesorio. Los profesionales creativos tienen memoria y buscan hacer siempre algo nuevo; si dispones de un espacio breve para anotar lo probado, úsalo en siguientes iteraciones.

## Más sobre escritura en diseño

Las palabras aparecen en un diseño por una razón: facilitar su comprensión y uso. Son contenido de diseño, no decoración. Aplica al texto la misma intención y minimalismo que al espaciado y al color. Antes de escribir, pregunta qué necesita comunicar el diseño y cómo puede hacerlo para ayudar a navegar por la experiencia.

Escribe desde la perspectiva del usuario final. Nombra los elementos según lo que el usuario entenderá en lenguaje simple, no según cómo está construido el sistema. El usuario gestiona notificaciones, no configura webhooks. Describe qué es algo o qué hace con términos claros, sin venderlo. La especificidad y legibilidad para usuarios nuevos siempre valen más que resultar ingenioso.

Usa la voz activa por defecto. Un CTA debe indicar exactamente qué ocurre al usarlo: «Guardar cambios», no «Enviar». Una acción mantiene el mismo nombre en todo el flujo: si el botón dice «Publicar», el toast debe decir «Publicado». El vocabulario de una interfaz es la señalización que permite aprender a navegar por el producto. La coherencia ayuda a las personas a orientarse.

Considera los errores y estados vacíos como momentos de orientación, no como estados de ánimo. Explica qué salió mal y cómo solucionarlo, con la voz de la interfaz y no con una voz humana. Los errores no se disculpan y nunca describen vagamente lo ocurrido. Una pantalla vacía es una invitación a actuar.

Mantén un tono conversacional: verbos directos, oraciones normales sin relleno y tono acorde con la marca y la audiencia. Haz que cada elemento escrito tenga exactamente una función.
