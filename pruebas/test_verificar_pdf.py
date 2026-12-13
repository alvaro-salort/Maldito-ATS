import tempfile
import unittest
from pathlib import Path

from pypdf import PdfWriter

from herramientas.verificar_pdf import inspeccionar_pdf, validar_capa_texto


class TestVerificarPdf(unittest.TestCase):
    def test_validacion_capa_texto_limpia(self):
        texto_limpio = (
            "Martín González\nDesarrollador Backend Senior\nBuenos Aires, Argentina\n"
            + ("Experiencia laboral destacada\n" * 10)
        )
        alertas = validar_capa_texto(texto_limpio, num_paginas=1, max_paginas=2)
        self.assertEqual(len(alertas), 0)

    def test_deteccion_texto_vacio(self):
        alertas = validar_capa_texto("")
        self.assertGreater(len(alertas), 0)
        self.assertIn("FALLO CRÍTICO", alertas[0])

    def test_deteccion_caracteres_cid_rotos(self):
        texto_roto = "Martín González (cid:123) Desarrollador" + ("\nlinea" * 15)
        alertas = validar_capa_texto(texto_roto)
        self.assertTrue(any("cid:" in a for a in alertas))

    def test_deteccion_caracter_reemplazo_unicode(self):
        texto_roto = "Martín González \ufffd Desarrollador" + ("\nlinea" * 15)
        alertas = validar_capa_texto(texto_roto)
        self.assertTrue(any("reemplazo Unicode" in a for a in alertas))

    def test_validacion_presupuesto_de_paginas(self):
        texto = "\n".join(f"Linea {i}" for i in range(15))
        alertas_max = validar_capa_texto(texto, num_paginas=3, max_paginas=2)
        self.assertTrue(any("ERROR DE EXTENSIÓN" in a for a in alertas_max))

        alertas_exactas = validar_capa_texto(texto, num_paginas=2, paginas_exactas=1)
        self.assertTrue(any("ERROR DE EXTENSIÓN" in a for a in alertas_exactas))

    def test_inspeccionar_pdf_real_cuenta_paginas(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = Path(tmp) / "cv_test.pdf"
            writer = PdfWriter()
            writer.add_blank_page(width=595, height=842)
            writer.add_blank_page(width=595, height=842)
            with open(pdf_path, "wb") as f:
                writer.write(f)
            _, num_paginas = inspeccionar_pdf(pdf_path)
            self.assertEqual(num_paginas, 2)


if __name__ == "__main__":
    unittest.main()
