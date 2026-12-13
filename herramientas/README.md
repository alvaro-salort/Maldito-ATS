# Herramientas de Soporte - Maldito ATS

Scripts en Python utilitarios para el flujo de búsqueda laboral:

- [`consulta_salarios.py`](consulta_salarios.py): Consulta rangos salariales locales (`datos_salarios.json`) normalizando razones sociales argentinas (`S.A.`, `S.R.L.`, `S.A.S.`).
- [`convertir_excel_salarios.py`](convertir_excel_salarios.py): Convierte planillas `.xlsx`, `.xlsm` o `.csv` (ej. Encuesta Sysarmy / Openqube) a `datos_salarios.json`.
- [`comparar_ofertas.py`](comparar_ofertas.py): Compara dos propuestas JSON (`--oferta1`, `--oferta2`, `--tipo-cambio`, `--json`) anualizando ARS/USD, aguinaldo y beneficios.
- [`generar_reporte.py`](generar_reporte.py): Genera el dashboard HTML offline `reporte_postulaciones.html` desde `registro_postulaciones.csv`.
- [`sanitizar_oferta.py`](sanitizar_oferta.py): Remueve HTML oculto y caracteres invisibles y detecta patrones de *prompt injection* en avisos externos.
- [`verificar_pdf.py`](verificar_pdf.py): Valida capa de texto limpia y presupuesto de páginas (`--max-paginas`, `--paginas-exactas`) de CVs y cartas en PDF.
- [`guardas_seguridad.py`](guardas_seguridad.py): Verifica las reglas de privacidad de `.gitignore`.
- [`validar_skills.py`](validar_skills.py): Linter de frontmatter para `.agents/skills/*/SKILL.md` y `.claude/commands/*.md`.
- [`verificar_robots.py`](verificar_robots.py): Verifica `robots.txt` (parser RFC 9309) con bloqueo SSRF a hosts privados/loopback.
