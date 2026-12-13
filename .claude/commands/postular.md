# /postular - Flujo Integral de Postulación

Ejecuta la skill [.agents/skills/asistente-postulaciones/SKILL.md](../../.agents/skills/asistente-postulaciones/SKILL.md) usando [PERFIL.md](../../PERFIL.md).

## Parámetros
- URL de la vacante o texto completo de la oferta.

## Pasos
1. **Lectura y Evaluación:** Obtener el aviso (`08-investigacion-web.md`), sanitizarlo con `herramientas/sanitizar_oferta.py`, aplicar compuertas de modalidad/idioma y calcular Fit Score (`03-evaluacion-ofertas.md`). Consultar `herramientas/consulta_salarios.py` si hay dataset.
2. **CV Adaptado:** Generar `cv/cv_<empresa>_<puesto>.html` (imprimible a PDF sin LaTeX pesado) o `.tex` opcional, respetando extensión exacta de 1–2 páginas, regla anti-eco y fechas con guion ASCII `-`.
3. **Carta y Formularios:** Redactar `cartas_presentacion/carta_<empresa>_<puesto>.html` (1 página, hechos verificados de la empresa) y, si aplica, `documentos/postulaciones/<empresa>_<puesto>_formulario.txt`.
4. **Verificación ATS:** Si se exportó PDF, ejecutar `python3 herramientas/verificar_pdf.py cv/cv_<empresa>_<puesto>.pdf --max-paginas 2`.
5. **Registro y Entrevista:** Registrar en `registro_postulaciones.csv` (`/resultado`) y resumir puntos clave para entrevista.
