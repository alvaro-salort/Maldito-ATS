#!/usr/bin/env python3
"""
Comparador Multidimensional de Ofertas Laborales - Maldito ATS

Compara propuestas laborales calculando compensación anualizada en ARS y USD,
beneficios (prepaga, bonos, SAC), ajustes por inflación y modalidad contractual.

Uso:
    python3 herramientas/comparar_ofertas.py --oferta1 oferta_a.json --oferta2 oferta_b.json --tipo-cambio 1250
    python3 herramientas/comparar_ofertas.py --demo
"""

import argparse
import json
import sys
from pathlib import Path


def calcular_compensacion_anual(oferta: dict, tipo_cambio_usd: float = 1250.0) -> dict:
    """Calcula el paquete anualizado estimado de una oferta."""
    modalidad = oferta.get("modalidad", "relacion_dependencia")
    sueldo_mensual = float(oferta.get("sueldo_mensual", 0))
    moneda = str(oferta.get("moneda", "ARS")).upper()
    bono_anual = float(oferta.get("bono_anual", 0))
    prepaga_valor_mensual = float(
        oferta.get("prepaga_estimada_mensual", 150000 if moneda == "ARS" else 120)
    )

    if modalidad == "relacion_dependencia":
        meses_sueldo = float(oferta.get("meses_al_ano", 13.0))
    else:
        meses_sueldo = float(oferta.get("meses_al_ano", 12.0))

    sueldo_anual = sueldo_mensual * meses_sueldo
    total_beneficios_anual = prepaga_valor_mensual * 12 + bono_anual
    total_anual_moneda_original = sueldo_anual + total_beneficios_anual

    if moneda == "USD":
        total_anual_usd = total_anual_moneda_original
        total_anual_ars = total_anual_usd * tipo_cambio_usd
    else:
        total_anual_ars = total_anual_moneda_original
        total_anual_usd = total_anual_ars / tipo_cambio_usd if tipo_cambio_usd > 0 else 0.0

    return {
        "empresa": oferta.get("empresa", "Empresa"),
        "modalidad": modalidad,
        "moneda_original": moneda,
        "sueldo_mensual": sueldo_mensual,
        "total_anual_ars": round(total_anual_ars, 2),
        "total_anual_usd": round(total_anual_usd, 2),
        "vacaciones_dias": oferta.get("vacaciones_dias", 14),
        "ajuste_inflacion": oferta.get("ajuste_inflacion", "No especificado"),
        "prepaga": oferta.get("prepaga", "Incluida"),
    }


def cargar_oferta(ruta: Path) -> dict:
    """Lee una oferta desde un archivo JSON."""
    if not ruta.exists():
        raise FileNotFoundError(f"No se encontró el archivo de oferta: {ruta}")
    with open(ruta, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"El archivo {ruta} debe contener un objeto JSON.")
    return data


def imprimir_comparativa(res1: dict, res2: dict):
    """Imprime una tabla comparativa clara en consola."""
    print("=" * 68)
    print(f"📊 COMPARATIVA DE OFERTAS: {res1['empresa']} vs {res2['empresa']}")
    print("=" * 68)
    print(f"{'Concepto':<25} | {res1['empresa']:<19} | {res2['empresa']:<19}")
    print("-" * 68)
    print(f"{'Modalidad':<25} | {res1['modalidad']:<19} | {res2['modalidad']:<19}")
    print(f"{'Sueldo Mensual':<25} | {res1['moneda_original']} {res1['sueldo_mensual']:<15,.0f} | {res2['moneda_original']} {res2['sueldo_mensual']:<15,.0f}")
    print(f"{'Total Anual (ARS est.)':<25} | ARS {res1['total_anual_ars']:<15,.0f} | ARS {res2['total_anual_ars']:<15,.0f}")
    print(f"{'Total Anual (USD est.)':<25} | USD {res1['total_anual_usd']:<15,.0f} | USD {res2['total_anual_usd']:<15,.0f}")
    print(f"{'Días de Vacaciones':<25} | {str(res1['vacaciones_dias']) + ' días':<19} | {str(res2['vacaciones_dias']) + ' días':<19}")
    print(f"{'Ajustes Inflación':<25} | {str(res1['ajuste_inflacion']):<19} | {str(res2['ajuste_inflacion']):<19}")
    print(f"{'Prepaga':<25} | {str(res1['prepaga']):<19} | {str(res2['prepaga']):<19}")
    print("=" * 68)


def _ofertas_demo() -> tuple[dict, dict]:
    return (
        {
            "empresa": "Fintech Local (Arg)",
            "modalidad": "relacion_dependencia",
            "sueldo_mensual": 3500000,
            "moneda": "ARS",
            "bono_anual": 3500000,
            "vacaciones_dias": 15,
            "ajuste_inflacion": "Trimestral IPC",
            "prepaga": "OSDE 310",
        },
        {
            "empresa": "Startup USA (Remote)",
            "modalidad": "contractor_usd",
            "sueldo_mensual": 4500,
            "moneda": "USD",
            "bono_anual": 2000,
            "vacaciones_dias": 20,
            "ajuste_inflacion": "Anual en USD",
            "prepaga": "Reintegro $150 USD",
        },
    )


def main():
    parser = argparse.ArgumentParser(description="Comparador de Ofertas Laborales - Maldito ATS")
    parser.add_argument("--oferta1", type=Path, help="Ruta JSON de la primera oferta")
    parser.add_argument("--oferta2", type=Path, help="Ruta JSON de la segunda oferta")
    parser.add_argument("--tipo-cambio", type=float, default=1250.0, help="Tipo de cambio USD/ARS orientativo")
    parser.add_argument("--json", action="store_true", help="Salida en formato JSON")
    parser.add_argument("--demo", action="store_true", help="Ejecutar con dos ofertas de ejemplo")

    args = parser.parse_args()

    if bool(args.oferta1) ^ bool(args.oferta2):
        print("Error: Debe especificar tanto --oferta1 como --oferta2.", file=sys.stderr)
        sys.exit(1)

    if args.oferta1 and args.oferta2:
        try:
            o1 = cargar_oferta(args.oferta1)
            o2 = cargar_oferta(args.oferta2)
        except Exception as e:
            print(f"Error al cargar ofertas: {e}", file=sys.stderr)
            sys.exit(1)
    elif args.demo or (not args.oferta1 and not args.oferta2):
        o1, o2 = _ofertas_demo()

    r1 = calcular_compensacion_anual(o1, tipo_cambio_usd=args.tipo_cambio)
    r2 = calcular_compensacion_anual(o2, tipo_cambio_usd=args.tipo_cambio)

    if args.json:
        print(json.dumps({"tipo_cambio_usd": args.tipo_cambio, "ofertas": [r1, r2]}, ensure_ascii=False, indent=2))
    else:
        imprimir_comparativa(r1, r2)


if __name__ == "__main__":
    main()
