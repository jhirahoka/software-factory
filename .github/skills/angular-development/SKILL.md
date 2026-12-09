---
name: angular-development
description: Reglas de desarrollo seguro, manipulación del DOM, desarrollo reactivo, gestión de errores, consumo de APIs, manejo de rutas y estilos para implementar código Angular. Úsala al crear o modificar componentes, servicios, rutas o estilos Angular.
---

# Skill: Desarrollo Angular

Reglas que aplica el agente `desarrollador-angular` al implementar código Angular. Complementan los [principios de desarrollo](../principios-desarrollo/SKILL.md) (Clean Architecture, SOLID, KISS y Clean Code); no los sustituyen.

## Desarrollo seguro

### Autenticación y autorización

- Usa `bcp-js-authentication` para autenticación y autorización cuando el proyecto la tenga adoptada.
- Protege las rutas con guards de esa librería y limita el acceso según los permisos requeridos.
- Mantén los guards en archivos separados y organiza la protección por niveles cuando el modelo de acceso lo necesite.

### Sanitización y validación

- No uses métodos `bypassSecurityTrust*` de `DomSanitizer`, porque omiten las protecciones integradas de Angular.
- No uses `innerHTML`.
- Prefiere interpolación y bindings de plantilla. Si es imprescindible tratar contenido externo, usa sanitización de Angular en un contexto compatible; no la presentes como mecanismo para validar o habilitar JavaScript arbitrario.
- No uses `eval()` para analizar ni ejecutar código.

### Datos sensibles

- No uses cookies para almacenar datos sensibles.
- Usa `bcp-js-storage` para el almacenamiento local del navegador cuando corresponda a la arquitectura del proyecto.
- Usa `bcp-js-crypto` de acuerdo con la política y el caso de uso para proteger datos sensibles. No implementes criptografía propia ni confundas hashing con cifrado reversible.

## Manipulación del DOM

### Manipulación directa

- Para cambios de estructura o contenido del DOM, prefiere directivas y APIs de Angular.
- Evita las variables globales `document` y `window`; inyecta el token `DOCUMENT` de `@angular/common` y usa la abstracción de `WINDOW` definida por el proyecto cuando sea necesaria, cuidando SSR e hidratación.
- Evita la manipulación directa del DOM mediante `ElementRef`; usa `Renderer2` cuando una interacción imperativa sea necesaria.
- Prefiere bindings nativos como `[style.prop]` y `[class.name]` frente a `ngStyle` y `ngClass` cuando resuelvan el caso con claridad.

### Enlaces de datos

- No uses `ngModel` ni `ngModelChange` para establecer enlaces de datos.
- Usa interpolación y property binding para vincular datos del modelo a la vista, y event binding para propagar eventos de la vista al modelo.
- Prefiere `input()` y `output()` a los decoradores `@Input()` y `@Output()` en código nuevo, respetando la versión de Angular del proyecto.
- Usa `model()` para enlaces bidireccionales explícitos cuando sean necesarios, en lugar de combinar manualmente `[prop]` y `(propChange)`.
- Prefiere `signal()` y `computed()` para el estado reactivo de componentes cuando aporten claridad.

### Detección de cambios

- Usa `OnPush` en componentes nuevos como opción predeterminada.
- Combina `OnPush` con signals cuando ayuden a que el estado y la vista se mantengan reactivos, evitando `markForCheck()` manual innecesario.
- Evita `Default` en código nuevo; migra componentes legados a `OnPush` cuando esté dentro del alcance.
- Considera zoneless en proyectos nuevos si la versión y las dependencias lo soportan. Verifica la API disponible en la versión instalada antes de configurarlo.

## Desarrollo reactivo

### Liberación de recursos

- Prefiere `toSignal()` para consumir observables desde componentes o plantillas cuando sea adecuado; evita suscripciones manuales y `async` si signals simplifican el flujo.
- Usa `takeUntilDestroyed()` con `DestroyRef` en lugar de `takeUntil` con un `Subject` manual.
- Evita `unsubscribe()` manual en `OnDestroy`, salvo casos no cubiertos por `takeUntilDestroyed()`; documenta el motivo.
- Usa el pipe `async` cuando no se utilice `toSignal()`, aprovechando su desuscripción automática.
- Usa `finalize` para liberar recursos asociados a un flujo cuando este finalice.

### Suscripciones anidadas

- No te suscribas dentro de otra suscripción.
- Usa operadores como `forkJoin`, `mergeMap`, `switchMap` o `concatMap` para combinar o transformar observables según la semántica requerida.
- Cuando el flujo viva en signals, evalúa `computed()` o `effect()` en lugar de anidar suscripciones.

### Lógica en suscripciones

- Mantén las suscripciones con más de cinco líneas libres de lógica extensa; extrae esa lógica a métodos o funciones.
- Usa operadores como `map`, `filter` o `switchMap` para transformar observables; no uses `pluck`, deprecado desde RxJS 7.
- Si el dato se consume como signal, evalúa trasladar la transformación a `computed()` y reserva los efectos para side effects.

### Reutilización de operadores

- No dupliques cadenas de operadores RxJS.
- Extrae cadenas repetidas a operadores personalizados con `pipe()` cuando el patrón se reutilice realmente.
- Ubica los operadores reutilizables en servicios o utilidades compartidas, según las convenciones del proyecto.

### Temporización

- No uses `setInterval` ni `setTimeout` para gestionar flujos de datos.
- Usa operadores RxJS como `interval` o `timer` para temporización reactiva.
- Si el resultado se consume en una plantilla, considera exponerlo como signal mediante `toSignal()`.
- Combina `interval` o `timer` con `takeUntilDestroyed()` para liberar automáticamente el flujo al destruir el componente.

## Gestión de errores

### Try/catch

- Usa `try/catch` para errores síncronos o flujos basados en promesas, y mantén el manejo de errores separado según las responsabilidades de componentes y servicios.
- No anides bloques `try/catch`.
- Si un bloque `try` supera diez líneas, divide la responsabilidad en métodos o funciones cuando sea posible.
- No suprimas los errores en `catch` y no uses `alert()`.
- Para errores asíncronos de observables, usa operadores RxJS; `try/catch` no captura por sí solo errores emitidos posteriormente.

### Manejo HTTP y observables

- Sigue la arquitectura existente para errores HTTP y usa `BcpErrorHandler` de `@bcp/js-networking/error` cuando esté disponible y corresponda.
- Usa excepciones o modelos de error específicos según el contrato existente.
- Usa `catchError` para manejar errores de observables. Devuelve `EMPTY` o `of(...)` solo cuando el contrato del flujo indique que debe completarse vacío o emitir un valor alternativo.

## Consumo de APIs

### Encapsulamiento

- Mantén las llamadas a APIs en servicios separados de componentes.
- Usa `bcp-js-networking` cuando sea la librería adoptada por el proyecto.
- Nombra los métodos según la operación HTTP y las convenciones locales, por ejemplo `getUser`, `createUser`, `updateUser` o `deleteUser`.

### Interceptores

- Usa interceptores de `bcp-js-networking` para modificar headers de solicitudes o respuestas cuando corresponda.
- No uses interceptores para cambiar el cuerpo de una solicitud; realiza esa transformación en el servicio responsable.
- No realices llamadas HTTP desde interceptores.

## Manejo de rutas

### Rutas descriptivas

- Usa constantes o enums para nombres de rutas cuando encaje con la estructura del proyecto.
- Usa nombres legibles y descriptivos en español, sin abreviaturas ni términos genéricos.
- Mantén las rutas en archivos separados por módulo o feature, de acuerdo con las convenciones existentes.
- Define una ruta de fallback para destinos inexistentes cuando corresponda.

### Carga diferida

- Prefiere componentes standalone para features nuevas, respetando la arquitectura existente.
- Organiza las rutas en una jerarquía que permita cargar solo lo necesario.
- Usa `loadComponent` para componentes standalone individuales y `loadChildren` para archivos de rutas standalone de features completos.
- Evita dependencias circulares entre features.

### Navegación

- Para navegación interna, no uses `href` en etiquetas `<a>`; usa `RouterLink`.
- No manipules directamente el historial del navegador con JavaScript; usa `Router` para navegación programática.

## Estilos

- Usa BEM para nombrar clases CSS, salvo que el proyecto tenga una convención establecida distinta.
