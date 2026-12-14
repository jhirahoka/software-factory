# Consumo de APIs

## Encapsulamiento

- Mantén las llamadas a APIs en servicios separados de componentes.
- Usa `bcp-js-networking` cuando sea la librería adoptada por el proyecto.
- Nombra los métodos según la operación HTTP y las convenciones locales, por ejemplo `getUser`, `createUser`, `updateUser` o `deleteUser`.

## Interceptores

- Usa interceptores de `bcp-js-networking` para modificar headers de solicitudes o respuestas cuando corresponda.
- No uses interceptores para cambiar el cuerpo de una solicitud; realiza esa transformación en el servicio responsable.
- No realices llamadas HTTP desde interceptores.
