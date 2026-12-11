# Gestión de errores

## Try/catch

- Usa `try/catch` para errores síncronos o flujos basados en promesas, y mantén el manejo de errores separado según las responsabilidades de componentes y servicios.
- No anides bloques `try/catch`.
- Si un bloque `try` supera diez líneas, divide la responsabilidad en métodos o funciones cuando sea posible.
- No suprimas los errores en `catch` y no uses `alert()`.
- Para errores asíncronos de observables, usa operadores RxJS; `try/catch` no captura por sí solo errores emitidos posteriormente.

## Manejo HTTP y observables

- Sigue la arquitectura existente para errores HTTP y usa `BcpErrorHandler` de `@bcp/js-networking/error` cuando esté disponible y corresponda.
- Usa excepciones o modelos de error específicos según el contrato existente.
- Usa `catchError` para manejar errores de observables. Devuelve `EMPTY` o `of(...)` solo cuando el contrato del flujo indique que debe completarse vacío o emitir un valor alternativo.
