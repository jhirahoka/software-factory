# Convenciones y organización

Estas convenciones son obligatorias en toda prueba unitaria que se escriba o modifique.

Estas reglas son agnósticas al framework concreto. Adapta los ejemplos a las utilidades de mocking y spies permitidas en el alcance, sin introducir frameworks no autorizados.

## Convención de nombres

- Los nombres deben ser descriptivos, explícitos y estar escritos en inglés correcto.
- El `describe` principal debe coincidir con la unidad bajo prueba.
- Los bloques `it` siguen la convención `Should/when`.

```ts
describe('@[unit of work]', () => {
  it('#Should [expected behavior] when [scenario/context]', () => {});
});
```

## Patrón AAA

- Arrange: organiza y configura los objetos necesarios.
- Act: ejecuta el método o acción bajo prueba.
- Assert: verifica el resultado esperado.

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

Con Vitest, usa `vi.spyOn(productService, 'findAll').mockReturnValue(of(products))`; la estructura AAA permanece.

## Agrupación y aserciones

- Organiza casos según comportamientos y ramas observables.
- Usa `describe` y contextos `when`.
- Exactamente un `expect` por prueba, sin excepciones; `expect.poll` y `expect.soft` también cuentan. Cada comprobación adicional va en otra prueba.
- Para esperar un estado previo usa la utilidad de espera del framework, sin `expect`.
- Define parámetros comunes con `beforeEach`.
