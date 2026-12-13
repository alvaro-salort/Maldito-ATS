# Herramientas de Soporte - Maldito ATS

Scripts en Python utilitarios para el flujo de búsqueda laboral:

- [`consulta_salarios.py`](consulta_salarios.py): Consulta rangos salariales locales (`datos_salarios.json`) normalizando razones sociales argentinas (`S.A.`, `S.R.L.`, `S.A.S.`).
- [`convertir_excel_salarios.py`](convertir_excel_salarios.py): Convierte planillas `.xlsx`, `.xlsm` o `.csv` (ej. Encuesta Sysarmy / Openqube) a `datos_salarios.json`.
- [`comparar_ofertas.py`](comparar_ofertas.py): Compara dos propuestas JSON (`--oferta1`, `--oferta2`, `--tipo-cambio`, `--json`) anualizando ARS/USD, aguinaldo y beneficios.
- [`verificar_pdf.py`](verificar_pdf.py): Valida que el PDF del CV tenga capa de texto limpia y legible por ATS.
- [`guardas_seguridad.py`](guardas_seguridad.py): Verifica las reglas de privacidad de `.gitignore`.
- [`validar_skills.py`](validar_skills.py): Linter de frontmatter para `.agents/skills/*/SKILL.md` y `.claude/commands/*.md`.
- [`verificar_robots.py`](verificar_robots.py): Verifica `robots.txt` con validación estricta de esquemas `http`/`https`.
