#!/usr/bin/env python3
"""
Exportador HTML -> PDF + Validación ATS - Maldito ATS

Convierte plantillas HTML (`cv/plantilla_cv.html`, `cartas_presentacion/plantilla_carta.html`)
directamente a PDF usando Chrome/Chromium headless y ejecuta `verificar_pdf.py`
automáticamente para validar capa de texto y cantidad de páginas.

Uso:
    python3 herramientas/exportar_pdf.py cv/cv_empresa_puesto.html --max-paginas 2
    python3 herramientas/exportar_pdf.py cartas_presentacion/carta_empresa.html --paginas-exactas 1
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from herramientas.verificar_pdf import inspeccionar_pdf, validar_capa_texto  # noqa: E402

NAVEGADORES = (
    "google-chrome",
    "chromium",
    "chromium-browser",
    "microsoft-edge",
)


def buscar_navegador() -> str | None:
    for nombre in NAVEGADORES:
        ruta = shutil.which(nombre)
        if ruta:
            return ruta
    return None


def exportar_html_a_pdf(
    ruta_html: Path,
    ruta_pdf: Path | None = None,
    navegador: str | None = None,
) -> Path:
    """Convierte `ruta_html` a PDF usando navegador headless."""
    if not ruta_html.exists():
        raise FileNotFoundError(f"No se encontró el archivo HTML: {ruta_html}")

    binario = navegador or buscar_navegador()
    if not binario:
        raise RuntimeError(
            "No se encontró Chrome/Chromium/Edge en PATH. Abrí el HTML en tu navegador y usá Ctrl+P -> Guardar como PDF."
        )

    destino = ruta_pdf or ruta_html.with_suffix(".pdf")
    destino.parent.mkdir(parents=True, exist_ok=True)
    uri = ruta_html.resolve().as_uri()

    cmd = [
        binario,
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={destino.resolve()}",
        uri,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if res.returncode != 0 or not destino.exists():
        raise RuntimeError(f"Error al exportar PDF ({res.returncode}): {res.stderr.strip()}")
    return destino


def main():
    parser = argparse.ArgumentParser(description="Exportador HTML a PDF con validación ATS - Maldito ATS")
    parser.add_argument("html", type=Path, help="Archivo HTML de entrada")
    parser.add_argument("--salida", type=Path, help="Ruta de salida PDF (por defecto mismo nombre .pdf)")
    parser.add_argument("--max-paginas", type=int, help="Máximo de páginas permitido (ej. 2 para CV)")
    parser.add_argument("--paginas-exactas", type=int, help="Cantidad exacta de páginas esperada (ej. 1 para carta)")
    args = parser.parse_args()

    try:
        pdf_generado = exportar_html_a_pdf(args.html, args.salida)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    texto, num_paginas = inspeccionar_pdf(pdf_generado)
    alertas = validar_capa_texto(
        texto,
        num_paginas=num_paginas,
        max_paginas=args.max_paginas,
        paginas_exactas=args.paginas_exactas,
    )

    print(f"✅ PDF generado: {pdf_generado} ({num_paginas or '?'} página/s, {len(texto)} caracteres)")
    if alertas:
        for a in alertas:
            print(f"⚠️ {a}", file=sys.stderr)
        sys.exit(1)
    print("✅ Capa de texto ATS y extensión verificadas sin errores.")


if __name__ == "__main__":
    main()
