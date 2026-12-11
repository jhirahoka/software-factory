---
name: principios-desarrollo
description: "Principios transversales de arquitectura y calidad: Clean Architecture, SOLID, KISS y Clean Code."
---

# Principios de desarrollo

Aplica estos principios en todo el código del proyecto.

## Clean Architecture y SOLID

- Mantén reglas de negocio independientes de interfaz e infraestructura.
- Dirige las dependencias hacia el dominio.
- En Angular, no pongas lógica de negocio en componentes ni plantillas; ubícala en servicios o casos de uso de dominio.
- Define responsabilidades y límites solo cuando aporten claridad.
- Una clase o módulo debe tener una responsabilidad clara.
- Permite extender sin modificar código existente.
- Depende de abstracciones y usa interfaces pequeñas.

## KISS y Clean Code

- Elige la solución más simple que cumpla la especificación.
- Evita abstracciones y configuraciones anticipadas.
- Usa nombres que revelen intención.
- Mantén funciones pequeñas y con un propósito.
- Elimina código muerto y comentarios redundantes.
- Trata errores explícitamente.
