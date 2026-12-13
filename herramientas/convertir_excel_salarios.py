#!/usr/bin/env python3
"""
Conversor de Datasets Salariales (Excel/CSV a JSON) - Maldito ATS

Convierte planillas de sueldos (.xlsx, .xlsm o .csv, por ejemplo exportaciones de
la Encuesta Sysarmy / Openqube) al formato JSON usado por `consulta_salarios.py`.

Uso:
    python3 herramientas/convertir_excel_salarios.py archivo_sueldos.xlsx --salida datos_salarios.json
"""

import argparse
import csv
import json
import sys
from pathlib import Path

ARCHIVO_SALIDA_DEFECTO = Path(__file__).resolve().parent.parent / "datos_salarios.json"


def _primer_valor(fila: dict, claves: tuple[str, ...], defecto: str = "") -> str:
    """Devuelve el primer valor no vacío buscando claves sin distinguir mayúsculas."""
    normalizado = {str(k).strip().lower(): v for k, v in fila.items() if k is not None}
    for clave in claves:
        valor = normalizado.get(clave)
        if valor is not None and str(valor).strip() != "":
            return str(valor).strip()
    return defecto


def _agregar_fila(datos_resultado: dict, fila: dict):
    empresa = _primer_valor(
        fila, ("empresa", "company", "organizacion", "empleador"), defecto="General"
    )
    rol = _primer_valor(
        fila, ("puesto", "role", "rol", "seniority", "cargo"), defecto="General"
    )
    salario = _primer_valor(
        fila,
        ("salario", "sueldo_neto", "sueldo_bruto", "sueldo", "salary", "compensacion"),
        defecto="0",
    )
    ciudad = _primer_valor(fila, ("ciudad", "city", "provincia", "ubicacion"), defecto="")

    empresas = datos_resultado["empresas"]
    if empresa not in empresas:
        empresas[empresa] = {"roles": {}}
    empresas[empresa]["roles"][rol] = salario
    if ciudad:
        ciudades = empresas[empresa].setdefault("ciudades", [])
        if ciudad not in ciudades:
            ciudades.append(ciudad)


def procesar_csv_o_excel(ruta_archivo: Path) -> dict:
    """Lee y estructura datos salariales desde CSV o Excel (.xlsx / .xlsm)."""
    datos_resultado = {
        "fuente": ruta_archivo.name,
        "empresas": {},
    }

    sufijo = ruta_archivo.suffix.lower()
    if sufijo == ".csv":
        with open(ruta_archivo, mode="r", encoding="utf-8", errors="ignore", newline="") as f:
            lector = csv.DictReader(f)
            for fila in lector:
                _agregar_fila(datos_resultado, fila)
        return datos_resultado

    if sufijo in {".xlsx", ".xlsm"}:
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise RuntimeError(
                "Para leer archivos Excel (.xlsx) instalá openpyxl: pip install openpyxl"
            ) from exc

        wb = load_workbook(filename=ruta_archivo, read_only=True, data_only=True)
        try:
            hoja = wb.active
            filas = hoja.iter_rows(values_only=True)
            encabezados = None
            for valores in filas:
                if valores and any(v is not None and str(v).strip() != "" for v in valores):
                    encabezados = [str(v).strip() if v is not None else "" for v in valores]
                    break
            if not encabezados:
                return datos_resultado
            for valores in filas:
                if not valores or not any(v is not None and str(v).strip() != "" for v in valores):
                    continue
                fila_dict = dict(zip(encabezados, valores))
                _agregar_fila(datos_resultado, fila_dict)
        finally:
            wb.close()
        return datos_resultado

    raise ValueError(f"Formato no soportado '{ruta_archivo.suffix}'. Usá .csv, .xlsx o .xlsm.")


def main():
    parser = argparse.ArgumentParser(description="Conversor de datos salariales a JSON - Maldito ATS")
    parser.add_argument("entrada", type=Path, help="Archivo CSV o Excel (.xlsx/.xlsm) de origen")
    parser.add_argument("--salida", type=Path, default=ARCHIVO_SALIDA_DEFECTO, help="Ruta de salida JSON")

    args = parser.parse_args()
    if not args.entrada.exists():
        print(f"Error: El archivo {args.entrada} no existe.", file=sys.stderr)
        sys.exit(1)

    try:
        resultado = procesar_csv_o_excel(args.entrada)
    except Exception as e:
        print(f"Error al procesar {args.entrada}: {e}", file=sys.stderr)
        sys.exit(1)

    with open(args.salida, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)

    print(f"✅ Datos salariales convertidos ({len(resultado['empresas'])} empresas) en: {args.salida}")


if __name__ == "__main__":
    main()
