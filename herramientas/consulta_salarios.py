#!/usr/bin/env python3
"""
Herramienta de Consulta de Salarios (Maldito ATS - Argentina y LATAM)

Consulta benchmarks salariales por empresa o puesto a partir de datasets locales
(generados con convertir_excel_salarios.py desde encuestas Sysarmy/Openqube o CSV/Excel).
"""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

ARCHIVO_DATOS = Path(__file__).resolve().parent.parent / "datos_salarios.json"

# Sufijos societarios y términos corporativos frecuentes en Argentina y LATAM
PATRONES_LIMPIEZA = [
    r"(?<!\w)s\.a\.i\.c\.?(?!\w)",
    r"(?<!\w)s\.c\.p\.a\.?(?!\w)",
    r"(?<!\w)s\.r\.l\.?(?!\w)",
    r"(?<!\w)s\.a\.s\.?(?!\w)",
    r"(?<!\w)s\.a\.u\.?(?!\w)",
    r"(?<!\w)s\.a\.?(?!\w)",
    r"\bsrl\b",
    r"\bsa\b",
    r"\bsas\b",
    r"\bargentina\b",
    r"\blatam\b",
    r"\bsur\b",
    r"\bservicios\b",
    r"\bgroup\b",
    r"\bholding\b",
    r"\btechnologies\b",
    r"\btech\b",
    r"\(.*?\)",
    r",\s*.*$",
]


def normalizar_texto(texto: str) -> str:
    """Normaliza texto eliminando tildes, sufijos societarios y espacios extra."""
    if not texto:
        return ""
    texto = texto.lower().strip()
    texto = unicodedata.normalize("NFKD", texto).encode("ASCII", "ignore").decode("utf-8")
    for patron in PATRONES_LIMPIEZA:
        texto = re.sub(patron, " ", texto, flags=re.IGNORECASE)
    return " ".join(texto.split())


def cargar_datos(ruta_archivo: Path = ARCHIVO_DATOS) -> dict:
    """Carga y valida el archivo de datos salariales JSON."""
    if not ruta_archivo.exists():
        return {"empresas": {}, "fuente": "Sysarmy / Openqube / Glassdoor"}
    try:
        with open(ruta_archivo, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error al leer {ruta_archivo}: {e}", file=sys.stderr)
        sys.exit(1)


def buscar_empresa(nombre_busqueda: str, datos: dict, ciudad: str | None = None) -> list[dict]:
    """Busca coincidencias de salarios para una empresa."""
    clave_busqueda = normalizar_texto(nombre_busqueda)
    if not clave_busqueda:
        return []

    resultados = []
    empresas = datos.get("empresas", {})
    for nombre_original, info in empresas.items():
        clave_empresa = normalizar_texto(nombre_original)
        if not clave_empresa:
            continue
        if clave_busqueda in clave_empresa or clave_empresa in clave_busqueda:
            res = {"empresa": nombre_original, "datos": info}
            if ciudad and "ciudades" in info:
                if ciudad.lower() in [c.lower() for c in info["ciudades"]]:
                    res["filtro_ciudad"] = ciudad
            resultados.append(res)

    return resultados


def main():
    parser = argparse.ArgumentParser(description="Consulta de Salarios y Benchmarks - Maldito ATS")
    parser.add_argument("empresa", nargs="?", help="Nombre de la empresa a consultar")
    parser.add_argument("--ciudad", help="Filtrar por ciudad o provincia (ej. Buenos Aires, Córdoba)")
    parser.add_argument("--json", action="store_true", help="Emitir salida en formato JSON")
    parser.add_argument("--listar-todas", action="store_true", help="Listar todas las empresas con datos disponibles")
    parser.add_argument("--archivo-datos", type=Path, default=ARCHIVO_DATOS, help="Ruta al archivo JSON de salarios")

    args = parser.parse_args()
    datos = cargar_datos(args.archivo_datos)

    if args.listar_todas:
        empresas = list(datos.get("empresas", {}).keys())
        if args.json:
            print(json.dumps({"empresas": empresas}, ensure_ascii=False, indent=2))
        else:
            print(f"Total de empresas registradas: {len(empresas)}")
            for emp in sorted(empresas):
                print(f"- {emp}")
        return

    if not args.empresa:
        parser.print_help()
        sys.exit(1)

    coincidencias = buscar_empresa(args.empresa, datos, args.ciudad)

    if args.json:
        print(json.dumps({"consulta": args.empresa, "resultados": coincidencias}, ensure_ascii=False, indent=2))
    elif not coincidencias:
        print(f"No se encontraron datos salariales registrados para '{args.empresa}'.")
        print("Tip: Importá una planilla CSV o Excel (.xlsx) con herramientas/convertir_excel_salarios.py.")
    else:
        print(f"=== Resultados de Salarios para '{args.empresa}' ===")
        for item in coincidencias:
            print(f"\nEmpresa: {item['empresa']}")
            detalles = item["datos"]
            for rol, info_rol in detalles.get("roles", {}).items():
                print(f"  * Puesto: {rol}")
                if isinstance(info_rol, dict):
                    for k, v in info_rol.items():
                        print(f"    - {k}: {v}")
                else:
                    print(f"    - Salario estimado: {info_rol}")


if __name__ == "__main__":
    main()
