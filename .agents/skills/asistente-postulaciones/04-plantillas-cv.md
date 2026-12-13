# Plantillas de CV, Reglas ATS y Validación PDF

## 1. Formato Principal (HTML Imprimible a PDF — Cero Dependencias)
Para evitar problemas de compilación con LaTeX/fuentes locales, el formato principal es **HTML semántico de una columna** (`cv/plantilla_cv.html`) optimizado para impresión directa a PDF desde navegador (`Ctrl+P` / `Cmd+P` -> Guardar como PDF, sin encabezados ni pies del navegador) y lectura limpia por ATS (Workday, Greenhouse, Lever, Bumeran, HiringRoom).

- **Archivo generado:** `cv/cv_<empresa>_<puesto>.html` (y opcionalmente `.tex` basado en `cv/cv_ejemplo.tex` si el usuario prefiere compilar en Overleaf/LuaLaTeX).
- **Encabezados estándar:**
  - En español: *Resumen Profesional*, *Experiencia Laboral*, *Educación*, *Habilidades Técnicas*, *Proyectos*, *Idiomas*.
  - En inglés (para roles internacionales): traducir todos los encabezados (*Professional Summary*, *Work Experience*, *Education*, *Technical Skills*, *Languages*) para no mezclar idiomas.

## 2. Reglas Críticas de Parseo ATS
1. **Columna única y texto seleccionable:** Sin barras de progreso gráficas (`Python 80%`), sin tablas complejas ni datos de contacto metidos solo dentro de íconos o links ocultos. El email, teléfono y URL de LinkedIn deben existir como texto plano visible.
2. **Rangos de fechas con guion ASCII simple (`-`):**
   - Escribir `Mar 2022 - Presente` o `2019 - 2022` con guion simple `-`. Evitar `--` en LaTeX o guiones raros: muchos ATS parten los rangos por `-` y pierden la fecha de fin si ven un en-dash (`–`).
   - En pasantías o contratos cortos dentro de un año, incluir mes de inicio y fin (`Ene 2023 - Jun 2023`), no solo el año.
3. **Estudios y certificaciones en curso:** Nunca poner un rango cerrado como `2024 - 2026` sin aclaración. Indicar explícitamente dentro de la entrada: `En curso (egreso estimado Dic 2026)`.
4. **Coherencia entre antigüedad y logros mostrados:** Un puesto de 2+ años con una sola viñeta parece de bajo impacto. Desglosar proyectos secundarios reales o etapas del rol sin inventar ni acortar fechas.
5. **Escapado en LaTeX (si se usa `.tex`):** Escapar `&` (`\&`), `%` (`\%` — un `%` sin escapar borra silenciosamente el resto de la línea), `$` (`\$`), `#` (`\#`) y `_` (`\_`). No usar `\vspace` entre `\item` dentro de `itemize`.

## 3. Extensión Estricta y Recorte por Señal
- **1 página exacta** para perfiles Junior / Semi-Senior (< 5 años) o roles que pidan síntesis.
- **2 páginas exactas** máximo para Senior / Lead (> 5 años). Nunca 1,15 ni 2,1 páginas con tres líneas sueltas al final.
- **Cómo recortar sin empeorar el CV (*Cut by signal*):**
  1. Eliminar duplicación entre *Habilidades* y *Experiencia*.
  2. Acortar relleno del resumen profesional (máx. 3–4 líneas).
  3. Recortar viñetas de experiencia con menor relación con **esta vacante** (sin importar si pertenecen a un puesto reciente o anterior), siempre conservando las viñetas que sostienen argumentos de la carta de presentación.
  4. Como último recurso, condensar roles antiguos (> 7 años) o certificaciones no relacionadas.

## 4. Exportación y Verificación Obligatoria del PDF
Para generar el PDF directo desde HTML (si tenés Chrome/Chromium) y validarlo en un paso:
```bash
python3 herramientas/exportar_pdf.py cv/cv_<empresa>_<puesto>.html --max-paginas 2
```
Si exportaste manualmente desde el navegador o LaTeX:
```bash
python3 herramientas/verificar_pdf.py cv/cv_<empresa>_<puesto>.pdf --max-paginas 2 --volcar-texto cv/cv_<empresa>_<puesto>.txt
```
Confirmar que:
- No haya errores `(cid:*)` ni caracteres de reemplazo ``.
- El orden de lectura extraído coincida con el visual.
- Todas las fechas tengan inicio y fin separados por `-`.
- Las palabras clave críticas del aviso aparezcan textualmente donde apliquen con honestidad.
