import unittest
from herramientas.validar_skills import RAIZ, validar_comando_md, validar_skill_md


class TestValidarSkills(unittest.TestCase):
    def test_todas_las_skills_y_comandos_validos(self):
        archivos_skill = sorted(RAIZ.glob(".agents/skills/*/SKILL.md"))
        archivos_comando = sorted(RAIZ.glob(".claude/commands/*.md"))

        self.assertEqual(len(archivos_skill), 12)
        self.assertEqual(len(archivos_comando), 11)

        errores: list[str] = []
        for skill in archivos_skill:
            validar_skill_md(skill, errores)
        for comando in archivos_comando:
            validar_comando_md(comando, errores)

        self.assertEqual(errores, [], f"Errores de validación: {errores}")


if __name__ == "__main__":
    unittest.main()
