#!/usr/bin/env python3
"""
Validador de PDF, Conteo de Páginas y Capa de Texto ATS - Maldito ATS

Verifica que el PDF del CV o Carta de Presentación contenga una capa de texto
limpia, legible por sistemas ATS, y cumpla con el presupuesto de páginas.

Uso:
    python3 herramientas/verificar_pdf.py cv/cv_ejemplo.pdf --max-paginas 2
    python3 herramientas/verificar_pdf.py cartas_presentacion/carta.pdf --paginas-exactas 1
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path


def inspeccionar_pdf(ruta_pdf: Path) -> tuple[str, int | None]:
    """Extrae texto y cantidad de páginas del PDF utilizando pypdf o herramientas Poppler."""
    if not ruta_pdf.exists():
        print(f"Error: El archivo PDF {ruta_pdf} no existe.", file=sys.stderr)
        sys.exit(1)

    texto = ""
    num_paginas: int | None = None

    try:
        from pypdf import PdfReader

        lector = PdfReader(str(ruta_pdf))
        num_paginas = len(lector.pages)
        for pagina in lector.pages:
            t = pagina.extract_text()
            if t:
                texto += t + "\n"
    except ImportError:
        pass

    if not texto.strip():
        try:
            res = subprocess.run(
                ["pdftotext", "-layout", "-enc", "UTF-8", str(ruta_pdf), "-"],
                capture_output=True,
                text=True,
                check=True,
            )
            texto = res.stdout
        except Exception:
            pass

    if num_paginas is None:
        try:
            info = subprocess.run(
                ["pdfinfo", str(ruta_pdf)],
                capture_output=True,
                text=True,
                check=True,
            )
            m = re.search(r"^Pages:\s*(\d+)", info.stdout, flags=re.MULTILINE)
            if m:
                num_paginas = int(m.group(1))
        except Exception:
            pass

    return texto, num_paginas


def extraer_texto_pdf(ruta_pdf: Path) -> str:
    """Compatibilidad: extrae únicamente el texto del PDF."""
    texto, _ = inspeccionar_pdf(ruta_pdf)
    return texto


def validar_capa_texto(
    texto: str,
    num_paginas: int | None = None,
    max_paginas: int | None = None,
    paginas_exactas: int | None = None,
) -> list[str]:
    """Valida calidad de texto extraído y presupuesto de páginas para ATS."""
    alertas = []
    if not texto.strip():
        alertas.append(
            "FALLO CRÍTICO: No se pudo extraer texto del PDF (el archivo podría ser una imagen escaneada o no tener capa de texto)."
        )
        return alertas

    if "(cid:" in texto:
        alertas.append("ADVERTENCIA: Se detectaron caracteres no mapeados (cid:*), posibles fuentes incompatibles.")
    if "\ufffd" in texto:
        alertas.append("ADVERTENCIA: Se detectaron caracteres de reemplazo Unicode (\ufffd).")

    lineas = [linea.strip() for linea in texto.splitlines() if linea.strip()]
    if len(lineas) < 10:
        alertas.append("ADVERTENCIA: El texto extraído tiene muy pocas líneas (< 10). Verifique el contenido del documento.")

    if num_paginas is not None:
        if paginas_exactas is not None and num_paginas != paginas_exactas:
            alertas.append(
                f"ERROR DE EXTENSIÓN: El PDF tiene {num_paginas} página(s) y se esperaban exactamente {paginas_exactas}."
            )
        elif max_paginas is not None and num_paginas > max_paginas:
            alertas.append(
                f"ERROR DE EXTENSIÓN: El PDF tiene {num_paginas} página(s) y el máximo permitido es {max_paginas}."
            )

    return alertas


def main():
    parser = argparse.ArgumentParser(description="Verificador de PDF para ATS - Maldito ATS")
    parser.add_argument("pdf", type=Path, help="Ruta al archivo PDF a verificar")
    parser.add_argument("--volcar-texto", type=Path, help="Guardar el texto extraído en un archivo de texto plano")
    parser.add_argument("--max-paginas", type=int, help="Cantidad máxima de páginas permitida (ej. 2 para CV)")
    parser.add_argument("--paginas-exactas", type=int, help="Cantidad exacta de páginas esperada (ej. 1 para carta)")

    args = parser.parse_args()
    texto, num_paginas = inspeccionar_pdf(args.pdf)
    alertas = validar_capa_texto(
        texto,
        num_paginas=num_paginas,
        max_paginas=args.max_paginas,
        paginas_exactas=args.paginas_exactas,
    )

    if args.volcar_texto:
        with open(args.volcar_texto, "w", encoding="utf-8") as f:
            f.write(texto)
        print(f"Texto extraído guardado en: {args.volcar_texto}")

    print(f"=== Reporte de Verificación ATS para '{args.pdf.name}' ===")
    if num_paginas is not None:
        print(f"Páginas detectadas: {num_paginas}")
    if alertas:
        for a in alertas:
            print(f"⚠️ {a}")
        sys.exit(1)
    else:
        print("✅ La capa de texto del PDF es limpia y totalmente legible por sistemas ATS.")
        print(f"Total de caracteres extraídos: {len(texto)}")


if __name__ == "__main__":
    main()
