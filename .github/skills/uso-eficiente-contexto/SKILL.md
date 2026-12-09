---
name: uso-eficiente-contexto
description: Guía para reducir contexto y tokens al asignar tareas, explorar repositorios, ejecutar trabajo y reportar resultados. Úsala en todas las tareas de los agentes.
---

# Skill: Uso eficiente del contexto y los tokens

Aplica estas pautas a las tareas que asignas, exploras, ejecutas o reportas. Complementan las instrucciones globales del repositorio; no sustituyen responsabilidades, dependencias, aprobaciones ni compuertas SDLC/TDD.

## Asignar tareas

- Incluye solo objetivo, alcance, restricciones, criterios de aceptación y contexto necesarios para ejecutar y verificar la tarea.
- Reutiliza rutas y artefactos existentes. Enlázalos o refiérelos en lugar de copiar su contenido completo cuando baste una referencia.
- Expresa criterios verificables y comunica al agente el contexto mínimo requerido; no dupliques información vigente ni encargues trabajo fuera del alcance autorizado.

## Explorar y leer

- Acota búsquedas y lecturas a los archivos o rangos pertinentes.
- No repitas consultas si la información disponible sigue vigente; amplía o ajusta la búsqueda solo si falta evidencia.
- Agrupa lecturas y comprobaciones independientes cuando sea práctico.
- Lee primero lo necesario para entender el cambio, sus dependencias y las validaciones afectadas; no inspecciones áreas ajenas al alcance.

## Ejecutar y paralelizar

- Elige la solución mínima que cumpla los criterios de aceptación y las convenciones del repositorio.
- Trabaja de forma autónoma dentro del alcance autorizado. No omitas validaciones o aprobaciones obligatorias; eleva al llamador los bloqueos y solicitudes de permiso.
- Paraleliza solo tareas independientes, sin duplicar agentes ni saltar dependencias. Ejecuta en secuencia el trabajo que dependa de resultados previos.
- Si el orquestador coordina en Herdr, remite bloqueos y actualizaciones al llamador mediante `hc send` conforme a la guía operativa.

## Informar resultados

- Entrega respuestas breves con resultados, pruebas o comprobaciones, bloqueos y riesgos relevantes.
- Respeta el formato de informe y las responsabilidades del rol asignado.
- Distingue claramente lo completado de lo pendiente; no declares éxito si una validación falló o no se ejecutó.
