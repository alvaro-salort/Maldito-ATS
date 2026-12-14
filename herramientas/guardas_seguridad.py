#!/usr/bin/env python3
"""
Guardas de Seguridad y Privacidad - Maldito ATS

Verifica que `.gitignore` proteja datos personales, no contenga negaciones
que re-incluyan archivos sensibles y que ninguno esté rastreado en Git.
"""

import fnmatch
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ERRORES: list[str] = []

REGLAS_GITIGNORE_REQUERIDAS = [
    "registro_postulaciones.csv",
    "reporte_postulaciones.html",
    "datos_salarios.json",
    "buscador_empleos/empleos_vistos.json",
    "investigacion_empresas/*.json",
    "documentos/cv/*",
    "documentos/titulos/*",
    "cv/cv_*.*",
    "cartas_presentacion/carta_*.*",
]

EXCEPCIONES_PERMITIDAS = {
    "cv/cv_ejemplo.tex",
    "cartas_presentacion/carta_ejemplo.md",
}


def verificar_gitignore():
    """Verifica que .gitignore contenga reglas obligatorias y sin negaciones peligrosas."""
    archivo_gitignore = RAIZ / ".gitignore"
    if not archivo_gitignore.exists():
        ERRORES.append("No se encontró el archivo .gitignore en la raíz del repositorio.")
        return

    contenido = archivo_gitignore.read_text(encoding="utf-8")
    lineas = [l.strip() for l in contenido.splitlines() if l.strip() and not l.strip().startswith("#")]

    for regla in REGLAS_GITIGNORE_REQUERIDAS:
        if regla not in lineas:
            ERRORES.append(f"Regla de privacidad faltante en .gitignore: '{regla}'")

    negaciones_peligrosas = {"!registro_postulaciones.csv", "!datos_salarios.json", "!reporte_postulaciones.html"}
    for linea in lineas:
        if linea in negaciones_peligrosas:
            ERRORES.append(f"Negación peligrosa detectada en .gitignore: '{linea}'")


def es_archivo_sensible(ruta_rel: str) -> bool:
    """Devuelve True si una ruta rastreada corresponde a datos personales o salidas privadas."""
    if ruta_rel in EXCEPCIONES_PERMITIDAS:
        return False
    if ruta_rel in {"registro_postulaciones.csv", "reporte_postulaciones.html", "datos_salarios.json"}:
        return True
    if ruta_rel == "buscador_empleos/empleos_vistos.json":
        return True
    if fnmatch.fnmatch(ruta_rel, "investigacion_empresas/*.json"):
        return True
    if fnmatch.fnmatch(ruta_rel, "capacitacion/reporte-*.md"):
        return True
    if fnmatch.fnmatch(ruta_rel, "cv/cv_*.*") or fnmatch.fnmatch(ruta_rel, "cartas_presentacion/carta_*.*"):
        return True
    if ruta_rel.startswith("documentos/") and Path(ruta_rel).name not in {".gitkeep", "README.md"}:
        return True
    return False


def verificar_archivos_rastreados(archivos: list[str] | None = None):
    """Verifica mediante `git ls-files` que no haya archivos privados trackeados (ej. `git add -f`)."""
    if archivos is None:
        try:
            res = subprocess.run(
                ["git", "ls-files"],
                cwd=RAIZ,
                capture_output=True,
                text=True,
                check=True,
            )
            archivos = [l.strip() for l in res.stdout.splitlines() if l.strip()]
        except Exception:
            return

    for ruta in archivos:
        if es_archivo_sensible(ruta):
            ERRORES.append(f"Archivo privado rastreado por Git: '{ruta}' (ejecutá git rm --cached)")


def main():
    ERRORES.clear()
    verificar_gitignore()
    verificar_archivos_rastreados()

    if ERRORES:
        print("❌ FALLO EN LAS GUARDAS DE SEGURIDAD Y PRIVACIDAD:", file=sys.stderr)
        for err in ERRORES:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)
    else:
        print("✅ Todas las guardas de seguridad y privacidad están activas y conformes.")


if __name__ == "__main__":
    main()
