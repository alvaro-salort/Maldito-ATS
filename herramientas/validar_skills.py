#!/usr/bin/env python3
"""
Validador de Skills y Comandos (Linter) - Maldito ATS

Verifica que todas las skills en `.agents/skills/*/SKILL.md` tengan frontmatter
válido (`name` y `description`) y que los comandos en `.claude/commands/*.md`
respeten su estructura básica.
"""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def _parsear_frontmatter(frontmatter: str) -> dict[str, str]:
    """Extrae pares clave-valor simples y multilínea de frontmatter YAML."""
    datos: dict[str, str] = {}
    clave_actual: str | None = None
    for linea in frontmatter.splitlines():
        if not linea.strip() or linea.lstrip().startswith("#"):
            continue
        if not linea.startswith((" ", "\t")) and ":" in linea:
            clave, valor = linea.split(":", 1)
            clave_actual = clave.strip()
            valor_limpio = valor.strip()
            datos[clave_actual] = "" if valor_limpio in {">", "|", ">-", "|-"} else valor_limpio
        elif clave_actual is not None:
            datos[clave_actual] = f"{datos[clave_actual]} {linea.strip()}".strip()
    return datos


def validar_skill_md(ruta_archivo: Path, errores: list[str] | None = None) -> list[str]:
    """Valida la estructura y frontmatter de un SKILL.md."""
    lista = errores if errores is not None else []
    rel = ruta_archivo.relative_to(RAIZ)
    contenido = ruta_archivo.read_text(encoding="utf-8")
    if not contenido.startswith("---"):
        lista.append(f"{rel}: No comienza con frontmatter YAML (---)")
        return lista
    partes = contenido.split("---", 2)
    if len(partes) < 3:
        lista.append(f"{rel}: Frontmatter YAML incompleto o mal cerrado")
        return lista

    meta = _parsear_frontmatter(partes[1])
    nombre = meta.get("name", "")
    descripcion = meta.get("description", "")

    if not nombre:
        lista.append(f"{rel}: Falta o está vacío el campo 'name:' en frontmatter")
    elif nombre != ruta_archivo.parent.name:
        lista.append(f"{rel}: 'name' ({nombre}) no coincide con el directorio ({ruta_archivo.parent.name})")
    if not descripcion:
        lista.append(f"{rel}: Falta o está vacío el campo 'description:' en frontmatter")
    if not partes[2].strip():
        lista.append(f"{rel}: El cuerpo del archivo SKILL.md está vacío")

    return lista


def validar_comando_md(ruta_archivo: Path, errores: list[str] | None = None) -> list[str]:
    """Valida que un comando .md tenga encabezado `# /<nombre>` y contenido."""
    lista = errores if errores is not None else []
    rel = ruta_archivo.relative_to(RAIZ)
    contenido = ruta_archivo.read_text(encoding="utf-8").strip()
    if not contenido:
        lista.append(f"{rel}: El archivo de comando está vacío")
        return lista
    primera_linea = contenido.splitlines()[0].strip()
    esperado = f"# /{ruta_archivo.stem}"
    if not re.match(rf"^#\s+/{re.escape(ruta_archivo.stem)}\b", primera_linea):
        lista.append(f"{rel}: La primera línea debe iniciar con '{esperado}' (encontrado: '{primera_linea}')")
    return lista


def main():
    errores: list[str] = []
    archivos_skill = sorted(RAIZ.glob(".agents/skills/*/SKILL.md"))
    archivos_comando = sorted(RAIZ.glob(".claude/commands/*.md"))

    if not archivos_skill:
        errores.append("No se encontraron archivos SKILL.md en .agents/skills/")
    if not archivos_comando:
        errores.append("No se encontraron comandos en .claude/commands/")

    for skill in archivos_skill:
        validar_skill_md(skill, errores)
    for comando in archivos_comando:
        validar_comando_md(comando, errores)

    if errores:
        print("❌ Errores detectados en la validación de Skills y Comandos:", file=sys.stderr)
        for err in errores:
            print(f"  - {err}", file=sys.stderr)
        sys.exit(1)

    print(
        f"✅ Validados {len(archivos_skill)} archivos SKILL.md y {len(archivos_comando)} comandos sin errores."
    )


if __name__ == "__main__":
    main()
