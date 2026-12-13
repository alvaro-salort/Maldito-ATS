import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook

from herramientas.convertir_excel_salarios import procesar_csv_o_excel


class TestConvertirExcelSalarios(unittest.TestCase):
    def test_conversion_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "sueldos.csv"
            ruta.write_text(
                "empresa,puesto,salario,ciudad\n"
                "MercadoLibre S.R.L.,Backend Senior,4500000,Buenos Aires\n",
                encoding="utf-8",
            )
            res = procesar_csv_o_excel(ruta)
            self.assertIn("MercadoLibre S.R.L.", res["empresas"])
            self.assertEqual(res["empresas"]["MercadoLibre S.R.L."]["roles"]["Backend Senior"], "4500000")
            self.assertEqual(res["empresas"]["MercadoLibre S.R.L."]["ciudades"], ["Buenos Aires"])

    def test_conversion_xlsx(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "sysarmy.xlsx"
            wb = Workbook()
            ws = wb.active
            ws.append(["Empresa", "Puesto", "Sueldo_Neto", "Provincia"])
            ws.append(["Globant S.A.", "Data Engineer", 3800000, "Córdoba"])
            ws.append(["Ualá", "Backend Go", 4200000, "CABA"])
            wb.save(ruta)

            res = procesar_csv_o_excel(ruta)
            self.assertIn("Globant S.A.", res["empresas"])
            self.assertEqual(res["empresas"]["Globant S.A."]["roles"]["Data Engineer"], "3800000")
            self.assertEqual(res["empresas"]["Ualá"]["ciudades"], ["CABA"])

    def test_extension_no_soportada(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "datos.txt"
            ruta.write_text("hola", encoding="utf-8")
            with self.assertRaises(ValueError):
                procesar_csv_o_excel(ruta)


if __name__ == "__main__":
    unittest.main()
