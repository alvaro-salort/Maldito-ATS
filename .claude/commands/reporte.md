# /reporte - Dashboard HTML de Postulaciones

Genera el reporte interactivo offline (`reporte_postulaciones.html`) ejecutando:

```bash
python3 herramientas/generar_reporte.py
```

Incluye automáticamente desde `registro_postulaciones.csv` y `buscador_empleos/empleos_vistos.json`:
- Total de postulaciones por estado (`borrador`, `postulado`, `en_proceso`, `entrevista_tecnica`, `oferta`, `rechazado`, `descartado`).
- Tasas de respuesta y conversión a entrevistas.
- Distribución por modalidad (`Remoto`, `Híbrido`, `Contractor USD`, etc.).
- Tabla filtrable con enlaces a avisos, CVs y cartas generadas.
