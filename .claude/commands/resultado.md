# /resultado - Registro y Seguimiento de Postulaciones

Registra o actualiza el estado de una postulación en el archivo local `registro_postulaciones.csv` (ignorado por Git).

## Estados Válidos
- `borrador`: CV/carta preparados pero aún no enviados.
- `postulado`: Postulación enviada.
- `en_proceso`: Screening o primer contacto con RRHH.
- `entrevista_tecnica`: Pruebas o entrevistas técnicas en curso.
- `oferta`: Propuesta formal recibida.
- `rechazado`: Proceso cerrado sin oferta (registrar aprendizajes/brechas).
- `descartado`: Descartado por el candidato.

## Columnas de `registro_postulaciones.csv`
`fecha,empresa,puesto,ubicacion,modalidad,sueldo_estimado,fit,estado,cv,carta,enlace,notas`

## Regla de Actualización
Buscar primero si ya existe una fila con la misma `(empresa, puesto)` (insensible a mayúsculas) para actualizar su estado y notas en lugar de duplicar filas.
