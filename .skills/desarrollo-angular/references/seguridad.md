# Desarrollo seguro

## Autenticación y autorización

- Usa `bcp-js-authentication` para autenticación y autorización cuando el proyecto la tenga adoptada.
- Protege las rutas con guards de esa librería y limita el acceso según los permisos requeridos.
- Mantén los guards en archivos separados y organiza la protección por niveles cuando el modelo de acceso lo necesite.

## Sanitización y validación

- No uses métodos `bypassSecurityTrust*` de `DomSanitizer`, porque omiten las protecciones integradas de Angular.
- No uses `innerHTML`.
- Prefiere interpolación y bindings de plantilla. Si es imprescindible tratar contenido externo, usa sanitización de Angular en un contexto compatible; no la presentes como mecanismo para validar o habilitar JavaScript arbitrario.
- No uses `eval()` para analizar ni ejecutar código.

## Datos sensibles

- No uses cookies para almacenar datos sensibles.
- Usa `bcp-js-storage` para el almacenamiento local del navegador cuando corresponda a la arquitectura del proyecto.
- Usa `bcp-js-crypto` de acuerdo con la política y el caso de uso para proteger datos sensibles. No implementes criptografía propia ni confundas hashing con cifrado reversible.
