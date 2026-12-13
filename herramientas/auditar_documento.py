#!/usr/bin/env python3
"""
Auditor Automático de Calidad, Anti-Eco, Estilo Natural y Grounding - Maldito ATS

Verifica CVs o cartas de presentación (.html, .md, .tex, .txt) antes de enviar:
1. Anti-Eco: secuencias de 5+ palabras copiadas del aviso (`--aviso`).
2. Estilo natural: clichés, vocabulario inflado, contrastes teatrales y restos de chat.
3. Fechas ATS: rangos con en-dash (`–`), em-dash (`—`) o `--` en lugar de `-`.
4. Grounding: tecnologías mencionadas en el documento ausentes en `PERFIL.md`.

Uso:
    python3 herramientas/auditar_documento.py cv/cv_empresa.html --aviso aviso.txt
    python3 herramientas/auditar_documento.py cartas_presentacion/carta.html --perfil PERFIL.md --json
"""

import argparse
import html
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PERFIL_DEFECTO = RAIZ / "PERFIL.md"

EXPRESIONES_ARTIFICIALES = [
    r"\bapasionado\s+por\b",
    r"\bsinergia(?:s)?\b",
    r"\bentorno\s+dinamico\b",
    r"\brobusto(?:s|a|as)?\b",
    r"\bde\s+vanguardia\b",
    r"\bapalancar\b",
    r"\btestimonio\s+de\b",
    r"\ben\s+el\s+panorama\s+actual\b",
    r"\ben\s+un\s+mundo\s+en\s+constante\s+cambio\b",
    r"\bno\s+(?:es|se\s+trata)\s+solo\b.{1,60}\bsino\b",
    r"\bnot\s+(?:just|only)\b.{1,60}\bbut\b",
    r"\b(?:delve|tapestry|testament|pivotal|showcase|underscore|landscape|leverage)\b",
    r"\b(?:espero\s+que\s+te\s+sirva|por\s+supuesto!|great\s+question!|i\s+hope\s+this\s+helps)\b",
]

RE_FECHA_NO_ASCII = re.compile(r"\b(?:19|20)\d{2}\s*(?:–|—|--)\s*(?:(?:19|20)\d{2}|presente|present|actualidad)\b", re.I)

TECNOLOGIAS_COMUNES = [
    "python", "golang", "typescript", "javascript", "java", "kotlin", "rust", "ruby", "php", "scala",
    "fastapi", "django", "flask", "react", "angular", "vue", "nextjs", "nodejs", "express", "nestjs",
    "postgresql", "mysql", "mongodb", "redis", "elasticsearch", "kafka", "rabbitmq", "airflow", "dbt",
    "spark", "snowflake", "bigquery", "docker", "kubernetes", "terraform", "ansible", "aws", "gcp",
    "azure", "graphql", "grpc", "pytorch", "tensorflow", "langchain",
]


def extraer_texto_plano(contenido: str, sufijo: str) -> str:
    """Extrae texto legible descartando bloques <style>/<script>/<head> en HTML."""
    if sufijo.lower() in {".html", ".htm"}:
        sin_meta = re.sub(r"(?is)<(head|style|script)[^>]*>.*?</\1>", " ", contenido)
        texto = html.unescape(re.sub(r"(?s)<[^>]+>", " ", sin_meta))
    else:
        texto = contenido
    return re.sub(r"\s+", " ", texto).strip()


def _normalizar_palabras(texto: str) -> list[str]:
    import unicodedata

    plano = unicodedata.normalize("NFKD", texto.lower()).encode("ASCII", "ignore").decode("utf-8")
    return re.findall(r"[a-z0-9]+", plano)


def detectar_ecos(texto_doc: str, texto_aviso: str, min_palabras: int = 5) -> list[str]:
    """Detecta secuencias de >= min_palabras copiadas textualmente del aviso."""
    palabras_doc = _normalizar_palabras(texto_doc)
    palabras_aviso = _normalizar_palabras(texto_aviso)
    if len(palabras_doc) < min_palabras or len(palabras_aviso) < min_palabras:
        return []

    ngramas_aviso = {
        tuple(palabras_aviso[i : i + min_palabras])
        for i in range(len(palabras_aviso) - min_palabras + 1)
    }
    hallazgos: list[str] = []
    vistos: set[tuple[str, ...]] = set()
    for i in range(len(palabras_doc) - min_palabras + 1):
        ng = tuple(palabras_doc[i : i + min_palabras])
        if ng in ngramas_aviso and ng not in vistos:
            vistos.add(ng)
            hallazgos.append(" ".join(ng))
    return hallazgos


def detectar_frases_artificiales(texto_doc: str) -> list[str]:
    import unicodedata

    sin_tildes = unicodedata.normalize("NFKD", texto_doc.lower()).encode("ASCII", "ignore").decode("utf-8")
    alertas: list[str] = []
    for patron in EXPRESIONES_ARTIFICIALES:
        for m in re.finditer(patron, sin_tildes, flags=re.IGNORECASE):
            alertas.append(m.group(0).strip())
    if texto_doc.count("—") > 1:
        alertas.append(f"Uso excesivo de guiones largos '—' ({texto_doc.count('—')})")
    return list(dict.fromkeys(alertas))


def detectar_tecnologias_no_respaldadas(texto_doc: str, contenido_perfil: str) -> list[str]:
    """Compara tecnologías nombradas en el documento contra PERFIL.md (omite si es plantilla sin completar)."""
    if "[TU_NOMBRE]" in contenido_perfil:
        return []
    doc_l = texto_doc.lower()
    perfil_l = contenido_perfil.lower()
    faltantes: list[str] = []
    for tech in TECNOLOGIAS_COMUNES:
        patron = rf"\b{re.escape(tech)}\b"
        if re.search(patron, doc_l) and not re.search(patron, perfil_l):
            faltantes.append(tech)
    return faltantes


def auditar_documento(
    ruta_doc: Path,
    ruta_perfil: Path | None = PERFIL_DEFECTO,
    ruta_aviso: Path | None = None,
) -> dict:
    """Ejecuta todas las comprobaciones determinísticas sobre un CV o carta."""
    crudo = ruta_doc.read_text(encoding="utf-8", errors="replace")
    texto = extraer_texto_plano(crudo, ruta_doc.suffix)

    fechas_rotas = RE_FECHA_NO_ASCII.findall(crudo)
    artificiales = detectar_frases_artificiales(texto)

    ecos: list[str] = []
    if ruta_aviso and ruta_aviso.exists():
        aviso_crudo = ruta_aviso.read_text(encoding="utf-8", errors="replace")
        ecos = detectar_ecos(texto, extraer_texto_plano(aviso_crudo, ruta_aviso.suffix))

    no_respaldadas: list[str] = []
    if ruta_perfil and ruta_perfil.exists():
        no_respaldadas = detectar_tecnologias_no_respaldadas(
            texto, ruta_perfil.read_text(encoding="utf-8", errors="replace")
        )

    alertas: list[str] = []
    if fechas_rotas:
        alertas.append(f"Fechas con guion no-ASCII (usar '-' simple): {', '.join(fechas_rotas)}")
    if ecos:
        alertas.append(f"Posible eco del aviso (5+ palabras seguidas): {', '.join(ecos[:5])}")
    if artificiales:
        alertas.append(f"Expresiones artificiales o clichés detectados: {', '.join(artificiales[:6])}")
    if no_respaldadas:
        alertas.append(f"Tecnologías no encontradas en PERFIL.md: {', '.join(no_respaldadas)}")

    return {
        "archivo": str(ruta_doc),
        "aprobado": len(alertas) == 0,
        "alertas": alertas,
        "detalle": {
            "fechas_no_ascii": fechas_rotas,
            "ecos_aviso": ecos,
            "frases_artificiales": artificiales,
            "tecnologias_sin_respaldo": no_respaldadas,
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Auditor de calidad, anti-eco y grounding - Maldito ATS")
    parser.add_argument("documento", type=Path, help="CV o carta (.html, .md, .tex, .txt)")
    parser.add_argument("--perfil", type=Path, default=PERFIL_DEFECTO, help="Ruta a PERFIL.md")
    parser.add_argument("--aviso", type=Path, help="Ruta al archivo de texto/HTML del aviso para chequeo anti-eco")
    parser.add_argument("--json", action="store_true", help="Salida JSON")
    args = parser.parse_args()

    if not args.documento.exists():
        print(f"Error: El archivo {args.documento} no existe.", file=sys.stderr)
        sys.exit(1)

    res = auditar_documento(args.documento, ruta_perfil=args.perfil, ruta_aviso=args.aviso)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"=== Auditoría de '{args.documento.name}' ===")
        if res["aprobado"]:
            print("✅ Documento limpio: sin ecos, sin clichés artificiales, fechas ATS correctas y stack respaldado.")
        else:
            for a in res["alertas"]:
                print(f"⚠️ {a}")

    sys.exit(0 if res["aprobado"] else 1)


if __name__ == "__main__":
    main()
