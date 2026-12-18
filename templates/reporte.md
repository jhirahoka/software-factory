# Reporte de coste

Instantánea consultada el **{momento}**, del **{desde}** hasta **{hasta}** (días en UTC). Incluye todas las sesiones y agentes de la fábrica en ese periodo, así que no es necesariamente el coste exclusivo del requerimiento: las cifras pueden incluir consumo de otros proyectos. El plan de referencia es **{plan}**.

## GitHub Copilot (AIC)

| Sesión / agente | AIC consumidos | % del plan | Modelo |
|---|---:|---:|---|
{filas}

## Claude Code (tokens)

{claude}

Los valores son redondeados y los totales pueden diferir por redondeo.

Fuente: **registros locales de Claude Code y Copilot** (`scripts/medir_coste.py`) y cuota mensual del plan consultada con `gh`. 1 AIC = 1 000 000 000 nano-AIU. El reporte de uso no es una facturación en dinero.
