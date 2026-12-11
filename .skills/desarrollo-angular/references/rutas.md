# Manejo de rutas

## Rutas descriptivas

- Usa constantes o enums para nombres de rutas cuando encaje con la estructura del proyecto.
- Usa nombres legibles y descriptivos en español, sin abreviaturas ni términos genéricos.
- Mantén las rutas en archivos separados por módulo o feature, de acuerdo con las convenciones existentes.
- Define una ruta de fallback para destinos inexistentes cuando corresponda.

## Carga diferida

- Prefiere componentes standalone para features nuevas, respetando la arquitectura existente.
- Organiza las rutas en una jerarquía que permita cargar solo lo necesario.
- Usa `loadComponent` para componentes standalone individuales y `loadChildren` para archivos de rutas standalone de features completos.
- Evita dependencias circulares entre features.

## Navegación

- Para navegación interna, no uses `href` en etiquetas `<a>`; usa `RouterLink`.
- No manipules directamente el historial del navegador con JavaScript; usa `Router` para navegación programática.
