#!/usr/bin/env python3
"""
Conversor de Datasets Salariales con Estadísticas (Excel/CSV a JSON) - Maldito ATS

Convierte planillas de sueldos (.xlsx, .xlsm o .csv, por ejemplo encuestas
Sysarmy / Openqube) calculando percentiles P25, Mediana (P50), P75 y cantidad
de muestras por empresa y puesto.

Uso:
    python3 herramientas/convertir_excel_salarios.py encuesta_sysarmy.xlsx
"""

import argparse
import csv
import json
import re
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


def parsear_monto(valor: object) -> float | None:
    """Convierte montos con separadores AR (`4.500.000` o `4.500.000,50`) o US a float."""
    if valor is None or isinstance(valor, bool):
        return None
    if isinstance(valor, (int, float)):
        num = float(valor)
        return num if num > 0 else None

    texto = re.sub(r"[^\d.,]", "", str(valor).strip())
    if not texto:
        return None

    # Caso típico argentino: `4.500.000` o `4.500.000,50`
    if "." in texto and "," in texto:
        if texto.rfind(",") > texto.rfind("."):
            texto = texto.replace(".", "").replace(",", ".")
        else:
            texto = texto.replace(",", "")
    elif texto.count(".") > 1 or (texto.count(".") == 1 and len(texto.split(".")[1]) == 3):
        texto = texto.replace(".", "")
    elif "," in texto:
        if len(texto.split(",")[-1]) == 3 and texto.count(",") >= 1:
            texto = texto.replace(",", "")
        else:
            texto = texto.replace(",", ".")

    try:
        num = float(texto)
        return num if num > 0 else None
    except ValueError:
        return None


def _percentil(ordenados: list[float], p: float) -> float:
    """Calcula percentil por interpolación lineal simple (p en 0..100)."""
    if len(ordenados) == 1:
        return round(ordenados[0], 2)
    pos = (len(ordenados) - 1) * (p / 100.0)
    bajo = int(pos)
    alto = min(bajo + 1, len(ordenados) - 1)
    frac = pos - bajo
    return round(ordenados[bajo] + (ordenados[alto] - ordenados[bajo]) * frac, 2)


def _registrar_muestra(acumulado: dict, fila: dict):
    empresa = _primer_valor(
        fila, ("empresa", "company", "organizacion", "empleador"), defecto="General"
    )
    rol = _primer_valor(
        fila, ("puesto", "role", "rol", "seniority", "cargo"), defecto="General"
    )
    salario_raw = _primer_valor(
        fila,
        ("salario", "sueldo_neto", "sueldo_bruto", "sueldo", "salary", "compensacion"),
        defecto="",
    )
    ciudad = _primer_valor(fila, ("ciudad", "city", "provincia", "ubicacion"), defecto="")

    entry = acumulado.setdefault(empresa, {"roles": {}, "ciudades": []})
    slot = entry["roles"].setdefault(rol, {"montos": [], "textos": []})
    monto = parsear_monto(salario_raw)
    if monto is not None:
        slot["montos"].append(monto)
    elif salario_raw:
        slot["textos"].append(salario_raw)

    if ciudad and ciudad not in entry["ciudades"]:
        entry["ciudades"].append(ciudad)


def _consolidar_estadisticas(fuente: str, acumulado: dict) -> dict:
    empresas: dict[str, dict] = {}
    for empresa, info in acumulado.items():
        roles_out: dict[str, object] = {}
        for rol, slot in info["roles"].items():
            montos = sorted(slot["montos"])
            if montos:
                roles_out[rol] = {
                    "p25": _percentil(montos, 25),
                    "mediana_p50": _percentil(montos, 50),
                    "p75": _percentil(montos, 75),
                    "muestras": len(montos),
                }
            elif slot["textos"]:
                roles_out[rol] = slot["textos"][-1]
            else:
                roles_out[rol] = "0"

        emp_obj: dict[str, object] = {"roles": roles_out}
        if info["ciudades"]:
            emp_obj["ciudades"] = info["ciudades"]
        empresas[empresa] = emp_obj

    return {"fuente": fuente, "empresas": empresas}


def procesar_csv_o_excel(ruta_archivo: Path) -> dict:
    """Lee planilla CSV o Excel (.xlsx/.xlsm) y agrupa percentiles por empresa y puesto."""
    acumulado: dict = {}
    sufijo = ruta_archivo.suffix.lower()

    if sufijo == ".csv":
        with open(ruta_archivo, mode="r", encoding="utf-8", errors="ignore", newline="") as f:
            for fila in csv.DictReader(f):
                _registrar_muestra(acumulado, fila)
        return _consolidar_estadisticas(ruta_archivo.name, acumulado)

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
                return {"fuente": ruta_archivo.name, "empresas": {}}
            for valores in filas:
                if not valores or not any(v is not None and str(v).strip() != "" for v in valores):
                    continue
                _registrar_muestra(acumulado, dict(zip(encabezados, valores)))
        finally:
            wb.close()
        return _consolidar_estadisticas(ruta_archivo.name, acumulado)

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
