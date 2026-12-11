# Manipulación del DOM

## Manipulación directa

- Para cambios de estructura o contenido del DOM, prefiere directivas y APIs de Angular.
- Evita las variables globales `document` y `window`; inyecta el token `DOCUMENT` de `@angular/common` y usa la abstracción de `WINDOW` definida por el proyecto cuando sea necesaria, cuidando SSR e hidratación.
- Evita la manipulación directa del DOM mediante `ElementRef`; usa `Renderer2` cuando una interacción imperativa sea necesaria.
- Prefiere bindings nativos como `[style.prop]` y `[class.name]` frente a `ngStyle` y `ngClass` cuando resuelvan el caso con claridad.

## Enlaces de datos

- No uses `ngModel` ni `ngModelChange` para establecer enlaces de datos.
- Usa interpolación y property binding para vincular datos del modelo a la vista, y event binding para propagar eventos de la vista al modelo.
- Prefiere `input()` y `output()` a los decoradores `@Input()` y `@Output()` en código nuevo, respetando la versión de Angular del proyecto.
- Usa `model()` para enlaces bidireccionales explícitos cuando sean necesarios, en lugar de combinar manualmente `[prop]` y `(propChange)`.
- Prefiere `signal()` y `computed()` para el estado reactivo de componentes cuando aporten claridad.

## Detección de cambios

- Usa `OnPush` en componentes nuevos como opción predeterminada.
- Combina `OnPush` con signals cuando ayuden a que el estado y la vista se mantengan reactivos, evitando `markForCheck()` manual innecesario.
- Evita `Default` en código nuevo; migra componentes legados a `OnPush` cuando esté dentro del alcance.
- Considera zoneless en proyectos nuevos si la versión y las dependencias lo soportan. Verifica la API disponible en la versión instalada antes de configurarlo.
