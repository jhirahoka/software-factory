# Desarrollo reactivo

## Liberación de recursos

- Prefiere `toSignal()` para consumir observables desde componentes o plantillas cuando sea adecuado; evita suscripciones manuales y `async` si signals simplifican el flujo.
- Usa `takeUntilDestroyed()` con `DestroyRef` en lugar de `takeUntil` con un `Subject` manual.
- Evita `unsubscribe()` manual en `OnDestroy`, salvo casos no cubiertos por `takeUntilDestroyed()`; documenta el motivo.
- Usa el pipe `async` cuando no se utilice `toSignal()`, aprovechando su desuscripción automática.
- Usa `finalize` para liberar recursos asociados a un flujo cuando este finalice.

## Suscripciones anidadas

- No te suscribas dentro de otra suscripción.
- Usa operadores como `forkJoin`, `mergeMap`, `switchMap` o `concatMap` para combinar o transformar observables según la semántica requerida.
- Cuando el flujo viva en signals, evalúa `computed()` o `effect()` en lugar de anidar suscripciones.

## Lógica en suscripciones

- Mantén las suscripciones con más de cinco líneas libres de lógica extensa; extrae esa lógica a métodos o funciones.
- Usa operadores como `map`, `filter` o `switchMap` para transformar observables; no uses `pluck`, deprecado desde RxJS 7.
- Si el dato se consume como signal, evalúa trasladar la transformación a `computed()` y reserva los efectos para side effects.

## Reutilización de operadores

- No dupliques cadenas de operadores RxJS.
- Extrae cadenas repetidas a operadores personalizados con `pipe()` cuando el patrón se reutilice realmente.
- Ubica los operadores reutilizables en servicios o utilidades compartidas, según las convenciones del proyecto.

## Temporización

- No uses `setInterval` ni `setTimeout` para gestionar flujos de datos.
- Usa operadores RxJS como `interval` o `timer` para temporización reactiva.
- Si el resultado se consume en una plantilla, considera exponerlo como signal mediante `toSignal()`.
- Combina `interval` o `timer` con `takeUntilDestroyed()` para liberar automáticamente el flujo al destruir el componente.
