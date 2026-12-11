# Dependencias y cobertura

## Evitar lógica

- Evita condicionales y estructuras de control dentro de las pruebas.
- Usa declaraciones sencillas durante la preparación.
- No escribas lógica de negocio ni cálculos complejos en las pruebas.

## Simulación de dependencias

- Usa spies y mocks del framework configurado: Jasmine (`spyOn`, `jasmine.createSpyObj`) o Vitest (`vi.spyOn`, `vi.fn`).
- No crees clases, módulos u objetos dummy propios.
- No reutilices objetos dummy entre pruebas.

## Pruebas anémicas

- Verifica un comportamiento determinado, no observaciones triviales.
- No compruebes únicamente si una clase está definida.

## Cobertura

- Persigue el 100 % de statements, branches, functions y lines cuando sea viable.
- Si no es alcanzable, documenta la brecha y su razón.
- En Angular, usa `TestBed` solo para integración, directivas, DOM, HTML o formularios.
