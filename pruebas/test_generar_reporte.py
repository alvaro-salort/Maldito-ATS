import json
import tempfile
import unittest
from pathlib import Path

from herramientas.generar_reporte import (
    calcular_metricas,
    cargar_postulaciones,
    generar_reporte,
)


class TestGenerarReporte(unittest.TestCase):
    def test_genera_html_sin_csv_previo(self):
        with tempfile.TemporaryDirectory() as tmp:
            salida = Path(tmp) / "reporte.html"
            metricas = generar_reporte(
                ruta_csv=Path(tmp) / "inexistente.csv",
                ruta_vistos=Path(tmp) / "vistos.json",
                ruta_salida=salida,
            )
            self.assertEqual(metricas["total"], 0)
            self.assertTrue(salida.exists())
            html_out = salida.read_text(encoding="utf-8")
            self.assertIn("Sin registros en registro_postulaciones.csv", html_out)

    def test_metricas_y_escapado_xss(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "reg.csv"
            csv_path.write_text(
                "fecha,empresa,puesto,ubicacion,modalidad,sueldo_estimado,fit,estado,cv,carta,enlace,notas\n"
                "2026-12-01,Fintech <script>alert(1)</script>,Backend Go,CABA,Remoto,4000 USD,88,entrevista_tecnica,cv/a.html,,javascript:alert(1),Buena charla\n"
                "2026-12-02,Banco Local,Python Dev,Buenos Aires,Híbrido,3500000 ARS,75,postulado,,,https://ejemplo.com/job,Enviado\n",
                encoding="utf-8",
            )
            vistos_path = Path(tmp) / "vistos.json"
            vistos_path.write_text(json.dumps({"vistos": {"a": {}, "b": {}}}), encoding="utf-8")
            salida = Path(tmp) / "reporte.html"

            filas = cargar_postulaciones(csv_path)
            self.assertEqual(len(filas), 2)
            metricas = generar_reporte(csv_path, vistos_path, salida)
            self.assertEqual(metricas["total"], 2)
            self.assertEqual(metricas["enviadas"], 2)
            self.assertEqual(metricas["tasa_respuesta"], 50.0)
            self.assertEqual(metricas["total_vistos"], 2)

            html_out = salida.read_text(encoding="utf-8")
            self.assertNotIn("<script>alert(1)</script>", html_out)
            self.assertNotIn("javascript:alert(1)", html_out)
            self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_out)
            self.assertIn("https://ejemplo.com/job", html_out)


if __name__ == "__main__":
    unittest.main()
