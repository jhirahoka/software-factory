---
name: principios-desarrollo
description: "Principios transversales de arquitectura y calidad: Clean Architecture, SOLID, KISS y Clean Code. Úsalos al diseñar, implementar, probar, documentar o revisar código."
---

# Principios de desarrollo

Aplica estos principios en todo el código del proyecto. Complementan las reglas específicas de Angular, pruebas y documentación; no las sustituyen.

## Clean Architecture

- Mantén las reglas de negocio independientes de interfaz de usuario e infraestructura.
- Dirige las dependencias hacia el dominio.
- En Angular, no pongas lógica de negocio en componentes ni plantillas; ubícala en servicios o casos de uso de dominio.
- Define en `plan.md` los límites entre dominio, aplicación, infraestructura e interfaz solo cuando sean necesarios.
- Antes de aprobar una implementación, verifica que una abstracción no revierta las dependencias hacia infraestructura o presentación.

## SOLID

- Una clase o módulo debe tener una responsabilidad clara.
- Permite extender el comportamiento sin modificar código existente.
- Dependencia de abstracciones, no de implementaciones concretas.
- Usa interfaces pequeñas y específicas.
- Elimina responsabilidades mezcladas o interfaces con métodos que el consumidor no necesita.

## KISS

- Elige la solución más simple que cumpla la especificación.
- No añadas abstracciones, configuraciones ni funcionalidades anticipadas.
- Una prueba, servicio o componente no debe introducir infraestructura que el alcance no requiere.
- Si falta un límite de arquitectura necesario, escala la aclaración al arquitecto antes de inventarlo.

## Clean Code

- Usa nombres que revelen intención.
- Mantén funciones pequeñas y con un propósito único.
- Elimina código muerto y comentarios que repitan lo expresado por el código.
- Trata errores de forma explícita, sin sustituirlos por fallos silenciosos.
- Mantén la misma convención de nombres, formato y manejo de errores que el proyecto.

## Aplicación por rol

- `arquitecto`: define límites de capa y responsabilidades en el plan.
- `desarrollador-angular`: aplica los principios al implementar.
- `pruebas-unitarias`: evita lógica compleja y comprueba comportamientos observables.
- `documentador-codigo`: detecta incumplimientos al documentar y devuelve el hallazgo al llamador sin corregir código.
- `revisor`: verifica arquitectura, responsabilidades, complejidad y calidad antes de aprobar.
