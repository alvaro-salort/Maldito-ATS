# /evaluar - Clasificación y Ranking de Ofertas

Evalúa y prioriza vacantes guardadas en `buscador_empleos/empleos_vistos.json` o una lista pegada por el usuario, aplicando [.agents/skills/asistente-postulaciones/03-evaluacion-ofertas.md](../../.agents/skills/asistente-postulaciones/03-evaluacion-ofertas.md) contra [PERFIL.md](../../PERFIL.md).

## Pasos
1. Cargar vacantes pendientes de evaluación.
2. Aplicar compuertas de modalidad/ubicación e idioma (`PASS` / `FLAG` / `FAIL`).
3. Puntuar (0–100) en Match Técnico, Experiencia, Compensación/Modalidad, Ajuste Cultural y Proyección.
4. Actualizar `estado: "evaluada"`, `score` y `brechas` en `buscador_empleos/empleos_vistos.json`.
5. Mostrar tabla ordenada de mayor a menor compatibilidad indicando cuáles priorizar con `/postular`.
