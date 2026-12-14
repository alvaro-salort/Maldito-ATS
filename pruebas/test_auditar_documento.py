import tempfile
import unittest
from pathlib import Path

from herramientas.auditar_documento import auditar_documento


class TestAuditarDocumento(unittest.TestCase):
    def test_detecta_ecos_cliches_fechas_y_stack_sin_respaldo(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            perfil = base / "PERFIL.md"
            perfil.write_text(
                "# Perfil de Juan Pérez\nStack: Python, FastAPI, Postgres, Docker, Go.\n",
                encoding="utf-8",
            )
            aviso = base / "aviso.txt"
            aviso.write_text(
                "Buscamos alguien capaz de escalar microservicios de alto rendimiento en la nube.",
                encoding="utf-8",
            )
            cv = base / "cv.html"
            cv.write_text(
                """<html><body>
                <p>2021–2024 Backend Engineer</p>
                <p>Apasionado por generar sinergias en un entorno dinámico.</p>
                <p>Capaz de escalar microservicios de alto rendimiento en proyectos PostgreSQL, Golang y Rust.</p>
                </body></html>""",
                encoding="utf-8",
            )

            res = auditar_documento(cv, ruta_perfil=perfil, ruta_aviso=aviso)
            self.assertFalse(res["aprobado"])
            det = res["detalle"]
            self.assertEqual(len(det["fechas_no_ascii"]), 1)
            self.assertGreater(len(det["ecos_aviso"]), 0)
            self.assertGreater(len(res["advertencias"]), 0)
            self.assertGreaterEqual(len(det["frases_artificiales"]), 2)
            # PostgreSQL y Golang deben quedar respaldados por Postgres y Go en PERFIL.md
            self.assertEqual(det["tecnologias_sin_respaldo"], ["rust"])

    def test_no_cruza_limites_de_vinietas_para_ecos(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            perfil = base / "PERFIL.md"
            perfil.write_text("# Perfil de Ana Gómez\nPython, PostgreSQL, Docker.\n", encoding="utf-8")
            aviso = base / "aviso.txt"
            aviso.write_text("Necesitamos experiencia en sistemas distribuidos en la nube.", encoding="utf-8")
            cv = base / "cv.html"
            cv.write_text(
                """<html><body>
                <ul>
                  <li>2022 - Presente: experiencia en sistemas</li>
                  <li>distribuidos en la nube con Python</li>
                </ul>
                </body></html>""",
                encoding="utf-8",
            )
            res = auditar_documento(cv, ruta_perfil=perfil, ruta_aviso=aviso)
            self.assertEqual(res["detalle"]["ecos_aviso"], [])
            self.assertTrue(res["aprobado"])

    def test_documento_limpio_aprueba(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            perfil = base / "PERFIL.md"
            perfil.write_text("# Perfil de Ana Gómez\nPython, PostgreSQL, Docker.\n", encoding="utf-8")
            cv = base / "cv.md"
            cv.write_text(
                "2022 - Presente | Backend Engineer\n"
                "- Reduje la latencia del servicio de pagos en un 35% migrando consultas críticas en PostgreSQL y Python.\n",
                encoding="utf-8",
            )
            res = auditar_documento(cv, ruta_perfil=perfil)
            self.assertTrue(res["aprobado"], f"Alertas inesperadas: {res['alertas']}")


if __name__ == "__main__":
    unittest.main()
