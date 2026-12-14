import unittest
from herramientas.guardas_seguridad import (
    ERRORES,
    RAIZ,
    es_archivo_sensible,
    verificar_archivos_rastreados,
    verificar_gitignore,
)


class TestGuardasSeguridad(unittest.TestCase):
    def setUp(self):
        ERRORES.clear()

    def test_gitignore_contiene_todas_las_reglas_obligatorias(self):
        verificar_gitignore()
        self.assertEqual(len(ERRORES), 0, f"Se encontraron fallos de seguridad: {ERRORES}")

    def test_archivos_sensibles_no_estan_en_el_arbol_ni_en_git(self):
        self.assertFalse((RAIZ / "registro_postulaciones.csv").exists())
        self.assertFalse((RAIZ / "datos_salarios.json").exists())
        verificar_archivos_rastreados()
        self.assertEqual(len(ERRORES), 0, f"Archivos sensibles trackeados: {ERRORES}")

    def test_deteccion_archivos_sensibles_forzados(self):
        self.assertTrue(es_archivo_sensible("cv/cv_mercadolibre_backend.pdf"))
        self.assertTrue(es_archivo_sensible("documentos/cv/mi_cv.pdf"))
        self.assertFalse(es_archivo_sensible("cv/cv_ejemplo.tex"))
        self.assertFalse(es_archivo_sensible("documentos/cv/.gitkeep"))

        verificar_archivos_rastreados(["README.md", "cv/cv_real.pdf"])
        self.assertEqual(len(ERRORES), 1)


if __name__ == "__main__":
    unittest.main()
