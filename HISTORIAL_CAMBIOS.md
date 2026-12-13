# Historial de Cambios - Maldito ATS

Todos los cambios notables de este proyecto se documentan en este archivo siguiendo [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/) y [Semantic Versioning](https://semver.org/lang/es/).

---

## [2.0.0] - 2026-12-13

### Simplificación y Fuente Única de Verdad
- **Perfil único (`PERFIL.md`):** unifica datos de contacto, idiomas, expectativas ARS/USD, experiencia XYZ y preferencias en un solo archivo, eliminando copias en `CLAUDE.md`, `01-perfil-candidato.md` y `cv/cv_maestro.md`.
- **Skills y comandos consolidados:** todas las skills portables viven en `.agents/skills/` (compatibles nativamente con **Antigravity**, **OpenCode**, **Cursor** y **Claude Code**) y los comandos en `.claude/commands/`, eliminando duplicados en `.opencode/` y las carpetas sin traducir en inglés (`job-application-assistant`, `job-scraper`, `upskill`).
- **Metodología traducida y adaptada a LATAM:** se incorporaron reglas de compuerta de idioma/modalidad, frontera de confianza anti prompt-injection en avisos, verificación previa con `verificar_robots.py`, formularios ATS con conteo exacto de caracteres, detección de publicaciones masivas, enlaces de búsqueda de referidos y planes de capacitación con mapa de calor.
- **Plantillas ligeras sin fuentes pesadas:** reemplazadas las fuentes binarias `OpenFonts/` (1,7 MB) y `carta.cls` por plantillas HTML/Markdown imprimibles a PDF desde el navegador (`cv/plantilla_cv.html`, `cartas_presentacion/plantilla_carta.html`, `cartas_presentacion/carta_ejemplo.md`).
- **Limpieza de comandos especulativos:** removidos comandos sin integración real (`sincronizar-gmail`, `sincronizar-notion`, `agregar-plantilla`, `agregar-portal`) y alineado `/reporte` (`reporte.md`).

### Herramientas Python y Pruebas
- Buscador determinístico contra APIs públicas (`Get on Board`, `Remotive`, `RemoteOK`) en `herramientas/buscar_ofertas.py`.
- Exportador HTML → PDF automático con Chrome/Chromium headless y validación ATS en `herramientas/exportar_pdf.py`.
- Auditoría automática de anti-eco, escritura natural, fechas ATS y grounding contra `PERFIL.md` en `herramientas/auditar_documento.py`.
- Estadísticas P25, mediana (P50), P75 y muestras por empresa/puesto en `herramientas/convertir_excel_salarios.py`.
- Estimación bruto → neto (aportes 17%, Ganancias opcional, Monotributo y comisión USD) en `herramientas/comparar_ofertas.py`.
- Generador determinístico de dashboard HTML offline en `herramientas/generar_reporte.py`.
- Sanitizador anti-inyección en `herramientas/sanitizar_oferta.py` y protección SSRF + parser RFC 9309 en `herramientas/verificar_robots.py`.
- Conteo de páginas (`--max-paginas`, `--paginas-exactas`) en `herramientas/verificar_pdf.py`, regla Anti-Eco y reglas de escritura natural en `02-estilo-redaccion.md` y skills de redacción.
- Corregida la normalización de sufijos societarios con punto (`S.R.L.`, `S.A.S.`, `S.A.`) en `herramientas/consulta_salarios.py`.
- Ampliado `herramientas/validar_skills.py` para validar tanto skills como comandos, y eliminados scripts muertos (`renombrar_proyecto.py`, `control_versiones.py`).
- Workflow de CI en `.github/workflows/ci.yml` ejecutando `pytest`, `validar_skills.py` y `guardas_seguridad.py`.

---

## [1.0.0] - 2026-08-26

### Lanzamiento Inicial de Maldito ATS
- Estructura inicial multi-agente para búsqueda laboral en Argentina y Latinoamérica, portales regionales, fórmulas XYZ y herramientas base en Python.
