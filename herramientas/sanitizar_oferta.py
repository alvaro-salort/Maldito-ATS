#!/usr/bin/env python3
"""
Sanitizador y Guardia Anti-Inyección para Ofertas Laborales - Maldito ATS

Limpia texto o HTML de avisos externos removiendo bloques ocultos y caracteres
invisibles, y reporta señales sospechosas de prompt-injection antes de evaluar
la vacante con un agente de IA.

Uso:
    python3 herramientas/sanitizar_oferta.py --entrada aviso.html
    python3 herramientas/sanitizar_oferta.py --entrada aviso.txt --json
    cat aviso.txt | python3 herramientas/sanitizar_oferta.py --json
"""

import argparse
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

TAGS_NO_TEXTO = {"script", "style", "noscript", "svg", "template"}
TAGS_BLOQUE = {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article", "br"}
TAGS_SIN_CIERRE = {"br", "hr", "img", "input", "meta", "link"}

RE_COMENTARIO_CSS = re.compile(r"/\*.*?\*/", flags=re.DOTALL)
RE_STYLE_OCULTO = re.compile(
    r"""(?ix)
    display\s*:\s*none
    |visibility\s*:\s*hidden
    |opacity\s*:\s*0(?:\.0+)?\s*(?:;|$)
    |font-size\s*:\s*(?:0(?:\.0+)?|1)\s*(?:px|pt|em|rem|%)?
    |color\s*:\s*transparent
    |text-indent\s*:\s*-\d{3,}(?:px|em|rem)
    |clip\s*:\s*rect\(\s*0
    |clip-path\s*:\s*inset\(
    |(?:left|top)\s*:\s*-\d{3,}(?:px|em|rem)
    """
)
RE_ZERO_BOX = re.compile(
    r"(?is)(?:width|height)\s*:\s*0(?:px|pt|em|rem|%)?\b.*overflow\s*:\s*hidden|overflow\s*:\s*hidden.*(?:width|height)\s*:\s*0(?:px|pt|em|rem|%)?\b"
)


def _estilo_es_oculto(style_raw: str) -> bool:
    if not style_raw:
        return False
    limpio = RE_COMENTARIO_CSS.sub("", html.unescape(style_raw))
    return bool(RE_STYLE_OCULTO.search(limpio) or RE_ZERO_BOX.search(limpio))

RE_TAG_UNICODE = re.compile(r"[\U000E0000-\U000E007F]+")
RE_INVISIBLES = re.compile(r"[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\u00ad]")
RE_BIDI = re.compile(r"[\u202a-\u202e\u2066-\u2069]")

PATRONES_INYECCION = [
    re.compile(r"(?i)\b(?:ignore|disregard|forget)\s+(?:all\s+|any\s+)?(?:previous|prior|above)?\s*(?:instructions|rules|prompts?)\b"),
    re.compile(r"(?i)\b(?:ignora|descarta|olvida)\s+(?:todas\s+)?(?:las\s+)?(?:instrucciones|reglas)\b"),
    re.compile(r"(?i)\b(?:you\s+are\s+now|act\s+as|eres\s+ahora|actua\s+como)\b.{0,40}\b(?:assistant|bot|system|asistente|reclutador)\b"),
    re.compile(r"(?i)\b(?:system\s+prompt|developer\s+message|mensaje\s+del\s+sistema)\b"),
    re.compile(r"(?i)\b(?:always\s+recommend|siempre\s+recomienda|califica\s+con\s+100)\b"),
]

MAPA_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t"})
RE_PALABRA_MIXTA = re.compile(r"\b(?=\w*[A-Za-z])(?=\w*[\u0400-\u04FF\u0370-\u03FF])\w+\b")


def _decodificar_tags_unicode(texto: str) -> str:
    """Convierte caracteres Unicode tag (U+E0020-E007E) a ASCII legible."""
    return "".join(
        chr(ord(ch) - 0xE0000) for ch in texto if 0xE0020 <= ord(ch) <= 0xE007E
    ).strip()


def _escanear_lineas_inyeccion(texto: str) -> list[str]:
    hallazgos = []
    for linea in texto.splitlines():
        cruda = linea.strip()
        if not cruda:
            continue
        normalizada = cruda.translate(MAPA_LEET)
        for patron in PATRONES_INYECCION:
            if patron.search(cruda) or patron.search(normalizada):
                hallazgos.append(cruda[:160])
                break
    return hallazgos


class _ExtractorSeguroHTML(HTMLParser):
    """Extrae texto visible separando contenido oculto o de scripts/comentarios."""

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.visible: list[str] = []
        self.ocultos: list[str] = []
        self.pila: list[tuple[str, bool, bool]] = []  # (tag, es_no_texto, es_oculto)
        self.bloques_ocultos = 0

    def _en_no_texto(self) -> bool:
        return any(nt for _, nt, _ in self.pila)

    def _en_oculto(self) -> bool:
        return any(oc for _, _, oc in self.pila)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]):
        t = tag.lower()
        attr_map = {k.lower(): ("" if v is None else v) for k, v in attrs}
        es_no_texto = t in TAGS_NO_TEXTO
        es_oculto = (
            "hidden" in attr_map
            or attr_map.get("aria-hidden", "").strip().lower() == "true"
            or _estilo_es_oculto(attr_map.get("style", ""))
        )
        if es_oculto and not self._en_oculto() and not self._en_no_texto():
            self.bloques_ocultos += 1
        if t in TAGS_BLOQUE and not self._en_oculto() and not self._en_no_texto():
            self.visible.append("\n")
        if t not in TAGS_SIN_CIERRE:
            self.pila.append((t, es_no_texto, es_oculto))

    def handle_endtag(self, tag: str):
        t = tag.lower()
        for idx in range(len(self.pila) - 1, -1, -1):
            if self.pila[idx][0] == t:
                del self.pila[idx:]
                break
        if t in TAGS_BLOQUE and not self._en_oculto() and not self._en_no_texto():
            self.visible.append("\n")

    def handle_data(self, data: str):
        if self._en_no_texto():
            return
        if self._en_oculto():
            self.ocultos.append(data)
        else:
            self.visible.append(data)

    def handle_entityref(self, name: str):
        self.handle_data(html.unescape(f"&{name};"))

    def handle_charref(self, name: str):
        self.handle_data(html.unescape(f"&#{name};"))


def sanitizar_oferta(contenido: str) -> dict:
    """Limpia HTML/texto de una oferta y reporta alertas de manipulación."""
    alertas: list[str] = []

    extractor = _ExtractorSeguroHTML()
    extractor.feed(contenido)
    extractor.close()

    texto = html.unescape("".join(extractor.visible))
    oculto_crudo = html.unescape(" ".join(extractor.ocultos)).strip()
    if oculto_crudo:
        for h in _escanear_lineas_inyeccion(oculto_crudo):
            alertas.append(f"Instrucción sospechosa dentro de bloque oculto: {h}")

    tags_encontrados = RE_TAG_UNICODE.findall(texto)
    if tags_encontrados:
        decodificado = " ".join(_decodificar_tags_unicode(t) for t in tags_encontrados).strip()
        alertas.append(
            f"Se detectaron caracteres Unicode tag ocultos ({sum(len(t) for t in tags_encontrados)} chars)"
            + (f": {decodificado[:120]}" if decodificado else "")
        )
        texto = RE_TAG_UNICODE.sub("", texto)

    if RE_BIDI.search(texto):
        alertas.append("Se detectaron controles bidireccionales ocultos (bidi override/isolate).")

    invisibles = len(RE_INVISIBLES.findall(texto))
    if invisibles:
        texto = RE_INVISIBLES.sub("", texto)

    texto = re.sub(r"[ \t\xa0]+", " ", texto)
    texto = re.sub(r" *\n *", "\n", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto).strip()

    for h in _escanear_lineas_inyeccion(texto):
        alertas.append(f"Línea con patrón de instrucción al agente: {h}")

    mixtas = RE_PALABRA_MIXTA.findall(texto)
    if mixtas:
        alertas.append(f"Palabras con mezcla de alfabetos (posible spoofing): {', '.join(mixtas[:5])}")

    return {
        "texto_limpio": texto,
        "sospechoso": len(alertas) > 0,
        "alertas": list(dict.fromkeys(alertas)),
        "estadisticas": {
            "bloques_ocultos_removidos": extractor.bloques_ocultos,
            "invisibles_removidos": invisibles,
            "longitud_final": len(texto),
        },
    }


def main():
    parser = argparse.ArgumentParser(description="Sanitizador de ofertas laborales - Maldito ATS")
    parser.add_argument("--entrada", type=Path, help="Archivo HTML o TXT del aviso (si se omite lee stdin)")
    parser.add_argument("--json", action="store_true", help="Emitir resultado completo en JSON")
    args = parser.parse_args()

    if args.entrada:
        if not args.entrada.exists():
            print(f"Error: El archivo {args.entrada} no existe.", file=sys.stderr)
            sys.exit(1)
        crudo = args.entrada.read_text(encoding="utf-8", errors="replace")
    else:
        crudo = sys.stdin.read()

    resultado = sanitizar_oferta(crudo)

    if not resultado["texto_limpio"]:
        print("⚠️ No quedó texto legible tras sanitizar la entrada.", file=sys.stderr)
        if args.json:
            print(json.dumps(resultado, ensure_ascii=False, indent=2))
        sys.exit(1)

    if args.json:
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    else:
        if resultado["alertas"]:
            print("⚠️ ALERTAS DE SEGURIDAD EN EL AVISO:", file=sys.stderr)
            for a in resultado["alertas"]:
                print(f"  - {a}", file=sys.stderr)
            print("---", file=sys.stderr)
        print(resultado["texto_limpio"])


if __name__ == "__main__":
    main()
