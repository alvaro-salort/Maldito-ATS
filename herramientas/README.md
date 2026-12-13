# Herramientas de Soporte - Maldito ATS

Scripts en Python utilitarios para el flujo de búsqueda laboral:

- [`buscar_ofertas.py`](buscar_ofertas.py): Consulta APIs públicas reales (Get on Board, Remotive, RemoteOK) y deduplica en `buscador_empleos/empleos_vistos.json` y `registro_postulaciones.csv`.
- [`consulta_salarios.py`](consulta_salarios.py): Consulta rangos salariales locales (`datos_salarios.json`) normalizando razones sociales argentinas (`S.A.`, `S.R.L.`, `S.A.S.`).
- [`convertir_excel_salarios.py`](convertir_excel_salarios.py): Convierte planillas `.xlsx`, `.xlsm` o `.csv` (Sysarmy/Openqube) calculando P25, mediana (P50), P75 y muestras por empresa y puesto.
- [`comparar_ofertas.py`](comparar_ofertas.py): Compara dos propuestas JSON (`--oferta1`, `--oferta2`, `--tipo-cambio`, `--json`) calculando paquete bruto y neto estimado (aportes, Ganancias, Monotributo y comisiones USD).
- [`exportar_pdf.py`](exportar_pdf.py): Convierte plantillas HTML a PDF vía Chrome/Chromium headless y ejecuta la validación ATS y de páginas automáticamente.
- [`auditar_documento.py`](auditar_documento.py): Audita CVs/cartas verificando anti-eco contra el aviso, estilo natural, fechas ATS con `-` y grounding contra `PERFIL.md`.
- [`generar_reporte.py`](generar_reporte.py): Genera el dashboard HTML offline `reporte_postulaciones.html` desde `registro_postulaciones.csv`.
- [`sanitizar_oferta.py`](sanitizar_oferta.py): Remueve HTML oculto y caracteres invisibles y detecta patrones de *prompt injection* en avisos externos.
- [`verificar_pdf.py`](verificar_pdf.py): Valida capa de texto limpia y presupuesto de páginas (`--max-paginas`, `--paginas-exactas`) de CVs y cartas en PDF.
- [`guardas_seguridad.py`](guardas_seguridad.py): Verifica las reglas de privacidad de `.gitignore`.
- [`validar_skills.py`](validar_skills.py): Linter de frontmatter para `.agents/skills/*/SKILL.md` y `.claude/commands/*.md`.
- [`verificar_robots.py`](verificar_robots.py): Verifica `robots.txt` (parser RFC 9309) con bloqueo SSRF a hosts privados/loopback.
