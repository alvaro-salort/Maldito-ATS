import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from herramientas.comparar_ofertas import calcular_compensacion_anual


class TestCompararOfertas(unittest.TestCase):
    def test_calculo_relacion_dependencia_con_aguinaldo(self):
        oferta = {
            "empresa": "Banco Local",
            "modalidad": "relacion_dependencia",
            "sueldo_mensual": 2000000,
            "moneda": "ARS",
            "bono_anual": 2000000,
            "prepaga_estimada_mensual": 150000,
        }
        res = calcular_compensacion_anual(oferta, tipo_cambio_usd=1000.0)
        self.assertEqual(res["total_anual_ars"], 29800000.0)
        self.assertEqual(res["total_anual_usd"], 29800.0)

    def test_calculo_contractor_usd(self):
        oferta = {
            "empresa": "Tech US",
            "modalidad": "contractor_usd",
            "sueldo_mensual": 4000,
            "moneda": "USD",
            "bono_anual": 0,
            "prepaga_estimada_mensual": 0,
        }
        res = calcular_compensacion_anual(oferta, tipo_cambio_usd=1200.0)
        self.assertEqual(res["total_anual_usd"], 48000.0)
        self.assertEqual(res["total_anual_ars"], 48000.0 * 1200.0)

    def test_cli_con_archivos_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            p1 = Path(tmp) / "o1.json"
            p2 = Path(tmp) / "o2.json"
            p1.write_text(
                json.dumps(
                    {
                        "empresa": "Local SA",
                        "modalidad": "relacion_dependencia",
                        "sueldo_mensual": 3000000,
                        "moneda": "ARS",
                        "prepaga_estimada_mensual": 0,
                    }
                ),
                encoding="utf-8",
            )
            p2.write_text(
                json.dumps(
                    {
                        "empresa": "Remota LLC",
                        "modalidad": "contractor_usd",
                        "sueldo_mensual": 3000,
                        "moneda": "USD",
                        "prepaga_estimada_mensual": 0,
                    }
                ),
                encoding="utf-8",
            )
            proc = subprocess.run(
                [
                    sys.executable,
                    "herramientas/comparar_ofertas.py",
                    "--oferta1",
                    str(p1),
                    "--oferta2",
                    str(p2),
                    "--tipo-cambio",
                    "1000",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            salida = json.loads(proc.stdout)
            self.assertEqual(salida["tipo_cambio_usd"], 1000.0)
            self.assertEqual(salida["ofertas"][0]["total_anual_ars"], 39000000.0)
            self.assertEqual(salida["ofertas"][1]["total_anual_usd"], 36000.0)


if __name__ == "__main__":
    unittest.main()
