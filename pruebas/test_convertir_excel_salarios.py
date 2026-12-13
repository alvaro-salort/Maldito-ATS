import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook

from herramientas.convertir_excel_salarios import parsear_monto, procesar_csv_o_excel


class TestConvertirExcelSalarios(unittest.TestCase):
    def test_parsear_montos_ar_y_us(self):
        self.assertEqual(parsear_monto("ARS 4.500.000"), 4500000.0)
        self.assertEqual(parsear_monto("3.800.000,50"), 3800000.5)
        self.assertEqual(parsear_monto(4200000), 4200000.0)
        self.assertIsNone(parsear_monto("N/A"))

    def test_conversion_csv_con_percentiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "sueldos.csv"
            ruta.write_text(
                "empresa,puesto,salario,ciudad\n"
                "MercadoLibre S.R.L.,Backend Senior,4000000,Buenos Aires\n"
                "MercadoLibre S.R.L.,Backend Senior,4500000,Buenos Aires\n"
                "MercadoLibre S.R.L.,Backend Senior,5000000,Córdoba\n",
                encoding="utf-8",
            )
            res = procesar_csv_o_excel(ruta)
            rol = res["empresas"]["MercadoLibre S.R.L."]["roles"]["Backend Senior"]
            self.assertEqual(rol["mediana_p50"], 4500000.0)
            self.assertEqual(rol["p25"], 4250000.0)
            self.assertEqual(rol["p75"], 4750000.0)
            self.assertEqual(rol["muestras"], 3)
            self.assertEqual(res["empresas"]["MercadoLibre S.R.L."]["ciudades"], ["Buenos Aires", "Córdoba"])

    def test_conversion_xlsx(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "sysarmy.xlsx"
            wb = Workbook()
            ws = wb.active
            ws.append(["Empresa", "Puesto", "Sueldo_Neto", "Provincia"])
            ws.append(["Globant S.A.", "Data Engineer", 3800000, "Córdoba"])
            ws.append(["Ualá", "Backend Go", "4.200.000", "CABA"])
            wb.save(ruta)

            res = procesar_csv_o_excel(ruta)
            self.assertEqual(res["empresas"]["Globant S.A."]["roles"]["Data Engineer"]["mediana_p50"], 3800000.0)
            self.assertEqual(res["empresas"]["Ualá"]["roles"]["Backend Go"]["mediana_p50"], 4200000.0)
            self.assertEqual(res["empresas"]["Ualá"]["ciudades"], ["CABA"])

    def test_extension_no_soportada(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "datos.txt"
            ruta.write_text("hola", encoding="utf-8")
            with self.assertRaises(ValueError):
                procesar_csv_o_excel(ruta)


if __name__ == "__main__":
    unittest.main()
