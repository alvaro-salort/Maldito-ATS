import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


class TestEstructuraArchivos(unittest.TestCase):
    def test_archivos_raiz_principales(self):
        archivos_esperados = [
            "README.md",
            "INICIO_RAPIDO.md",
            "HISTORIAL_CAMBIOS.md",
            "PERFIL.md",
            "OPENCODE.md",
            "AGENTS.md",
            "CLAUDE.md",
            ".gitignore",
            "requirements.txt",
        ]
        for archivo in archivos_esperados:
            self.assertTrue((RAIZ / archivo).exists(), f"Falta el archivo principal {archivo}")

    def test_directorios_y_plantillas_unificadas(self):
        rutas_esperadas = [
            "cv/plantilla_cv.html",
            "cartas_presentacion/plantilla_carta.html",
            "cartas_presentacion/carta_ejemplo.md",
            "plantillas/README.md",
            "herramientas/README.md",
            "herramientas/buscar_ofertas.py",
            "herramientas/exportar_pdf.py",
            "herramientas/auditar_documento.py",
            "herramientas/generar_reporte.py",
            "herramientas/sanitizar_oferta.py",
            ".github/workflows/ci.yml",
            "documentos/cv",
            "buscador_empleos",
            "investigacion_empresas",
            "capacitacion",
            "pruebas",
            ".agents/skills",
            ".claude/commands",
        ]
        for ruta in rutas_esperadas:
            self.assertTrue((RAIZ / ruta).exists(), f"Falta la ruta esperada {ruta}")

    def test_sin_duplicados_eliminados(self):
        rutas_eliminadas = [
            ".opencode",
            ".claude/skills",
            "cartas_presentacion/OpenFonts",
            "cv/main_example.tex",
            "herramientas/renombrar_proyecto.py",
            "herramientas/control_versiones.py",
        ]
        for ruta in rutas_eliminadas:
            self.assertFalse((RAIZ / ruta).exists(), f"No debería existir {ruta}")

    def test_skills_unificadas_existen(self):
        skills_esperadas = [
            "asistente-postulaciones",
            "buscador-empleos",
            "capacitacion",
            "busqueda-linkedin",
            "busqueda-bumeran",
            "busqueda-computrabajo",
            "busqueda-getonbrd",
            "busqueda-remota",
            "redactor-vinietas",
            "optimizador-linkedin",
            "mensajes-networking",
            "comparador-ofertas",
        ]
        for skill in skills_esperadas:
            ruta_skill = RAIZ / ".agents" / "skills" / skill / "SKILL.md"
            self.assertTrue(ruta_skill.exists(), f"Falta la skill {skill}")


if __name__ == "__main__":
    unittest.main()
