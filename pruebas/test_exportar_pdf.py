import tempfile
import unittest
from pathlib import Path

from herramientas.exportar_pdf import buscar_navegador, exportar_html_a_pdf
from herramientas.verificar_pdf import inspeccionar_pdf, validar_capa_texto

RAIZ = Path(__file__).resolve().parent.parent


class TestExportarPdf(unittest.TestCase):
    def test_error_si_html_no_existe(self):
        with self.assertRaises(FileNotFoundError):
            exportar_html_a_pdf(Path("/no/existe/cv.html"))

    def test_exporta_plantillas_reales_si_hay_navegador(self):
        nav = buscar_navegador()
        if not nav:
            self.skipTest("Chrome/Chromium no disponible en este entorno")

        with tempfile.TemporaryDirectory() as tmp:
            pdf_cv = exportar_html_a_pdf(
                RAIZ / "cv" / "plantilla_cv.html",
                Path(tmp) / "cv.pdf",
                navegador=nav,
            )
            texto, paginas = inspeccionar_pdf(pdf_cv)
            alertas = validar_capa_texto(texto, num_paginas=paginas, max_paginas=2)
            self.assertEqual(alertas, [], f"Alertas en CV PDF: {alertas}")
            self.assertIn("Martín González", texto)

            pdf_carta = exportar_html_a_pdf(
                RAIZ / "cartas_presentacion" / "plantilla_carta.html",
                Path(tmp) / "carta.pdf",
                navegador=nav,
            )
            texto_c, paginas_c = inspeccionar_pdf(pdf_carta)
            alertas_c = validar_capa_texto(texto_c, num_paginas=paginas_c, paginas_exactas=1)
            self.assertEqual(alertas_c, [], f"Alertas en Carta PDF: {alertas_c}")


if __name__ == "__main__":
    unittest.main()
