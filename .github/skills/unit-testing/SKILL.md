---
name: unit-testing
description: Reglas de estilo para pruebas unitarias, agnósticas al framework, con nombres Should/when, patrón AAA, agrupación de casos, aserciones, simulación de dependencias, cobertura y uso limitado de TestBed en pruebas Angular. Úsala al escribir o revisar pruebas unitarias.
---

# Skill: Pruebas unitarias

Reglas de estilo que aplican los agentes de pruebas al escribir o revisar pruebas unitarias. Complementan los [principios de desarrollo](../principios-desarrollo/SKILL.md) (Clean Code, KISS); no los sustituyen.

Estas reglas son agnósticas al framework concreto. Adapta los ejemplos a las utilidades de mocking y spies permitidas en el alcance, sin introducir frameworks no autorizados.

## Convención de nombres

- Los nombres de las pruebas deben ser descriptivos, explícitos y estar escritos en inglés correcto.
- El `describe` principal debe coincidir con la unidad bajo prueba (componente, directiva, servicio, entre otros).
- Los bloques `it` deben seguir la convención Should/when.
- Ejemplo:
  ```ts
  describe('@[unit of work]', () => {
    it('#Should [expected behavior] when [scenario/context]', () => {});
  });
  ```

## Organización de las pruebas (patrón AAA)

- **Arrange:** organiza y configura los objetos necesarios.
- **Act:** ejecuta el método o acción bajo prueba.
- **Assert:** verifica el resultado esperado.
- Ejemplo:
  ```ts
  it('#Should return products when the component initializes', () => {
    // Arrange
    const products = [{ name: 'DUMMY' }];
    spyOn(productService, 'findAll').and.returnValue(of(products));

    // Act
    component.findProducts();

    // Assert
    expect(component.products).toEqual(products);
  });
  ```
- El ejemplo usa `spyOn` de Jasmine. Con Vitest, el equivalente es `vi.spyOn(productService, 'findAll').mockReturnValue(of(products))`. La estructura AAA es la misma en ambos frameworks.

## Agrupación de casos

- Organiza los casos según los comportamientos esperados y las ramas observables de la unidad bajo prueba.
- Usa `describe` para agrupar caminos de una acción.
- Usa `when` en los bloques `describe` para identificar la acción o el contexto de los escenarios `it`. Las acciones suelen corresponder a métodos públicos, como `initialize` o `ngOnInit`.
- Ejemplo:
  ```ts
  describe('@[unit of work]', () => {
    describe('when [scenario/context]', () => {
      it('#Should [expected behavior one] when [condition]', () => {});
      it('#Should [expected behavior two] when [condition]', () => {});
    });
  });
  ```

## Aserciones por prueba

- Prefiere una comprobación (`expect`) por `it`, creando una prueba independiente por escenario o comportamiento.
- Permite más de un `expect` solo cuando todas las aserciones verifican el mismo comportamiento observable. No mezcles comportamientos distintos en una prueba.
- Define parámetros comunes de un grupo de pruebas con `beforeEach`.

## Evitar lógica en las pruebas

- Evita concatenación manual de cadenas, condicionales (`if`, `while`, `for`, `switch`) y otras estructuras de control dentro de la prueba.
- Usa declaraciones sencillas durante la preparación.
- No escribas lógica de negocio ni cálculos complejos en las pruebas unitarias.

## Simulación de dependencias

- Usa las utilidades de mocking y spies que ofrece el framework de pruebas configurado en el proyecto (p. ej. Jasmine: `spyOn`, `jasmine.createSpyObj`; Vitest: `vi.spyOn`, `vi.fn`).
- No crees clases, módulos u objetos dummy propios para simular dependencias o respuestas.
- No reutilices clases, módulos u objetos dummy entre distintas pruebas.

## Evitar pruebas anémicas

- Verifica un comportamiento determinado, no enumeres tareas u observaciones de todo lo que hace el código.
- Escribe pruebas que aseguren la funcionalidad de forma integral.
- No compruebes únicamente si una clase está definida ni añadas comprobaciones innecesarias.

## Cobertura

- Persigue el 100 % de cobertura en statements, branches, functions y lines de la unidad bajo prueba cuando sea viable.
- Si no es alcanzable por restricciones del framework, código legado o alcance acotado por el usuario, documenta explícitamente la brecha y su razón; no declares la cobertura cumplida.
- Aplica estas reglas con las utilidades del framework de pruebas del proyecto, sea cual sea. Los ejemplos de Jasmine y Vitest son equivalentes; no introduzcas un framework distinto al ya configurado.
- En Angular, evita crear archivos con clases vacías para simular dependencias externas o la inyección de dependencias.
- En Angular, usa `TestBed` solo cuando sea estrictamente indispensable: pruebas de integración, directivas, manipulación del DOM, comportamiento en HTML o formularios.
