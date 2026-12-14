#!/usr/bin/env python3
"""
Verificador Ético de Robots.txt y Guardián Anti-SSRF - Maldito ATS

Verifica que las URLs externas sean públicas (incluyendo cada salto HTTP de
redirección), limita el tamaño de descarga de `robots.txt` (512 KiB) y evalúa
reglas con parser estricto RFC 9309 (tolera líneas en blanco y usa longest-match).
"""

import argparse
import ipaddress
import socket
import sys
import urllib.error
import urllib.request
from urllib.parse import urlparse

MAX_ROBOTS_BYTES = 512 * 1024  # 512 KiB según RFC 9309
MAX_REDIRECCIONES = 5


def es_host_publico(hostname: str) -> bool:
    """Rechaza localhost y cualquier IP privada, loopback, link-local o reservada."""
    if not hostname:
        return False
    host = hostname.strip().lower().rstrip(".")
    if host in {"localhost", "localhost.localdomain"} or host.endswith(".local"):
        return False

    try:
        ip = ipaddress.ip_address(host)
        return ip.is_global and not (
            ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast
        )
    except ValueError:
        pass

    try:
        infos = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    except socket.gaierror:
        return False

    if not infos:
        return False

    for info in infos:
        ip_str = info[4][0].split("%", 1)[0]
        try:
            ip = ipaddress.ip_address(ip_str)
        except ValueError:
            return False
        if (
            not ip.is_global
            or ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
        ):
            return False
    return True


def validar_url_publica(url: str) -> tuple[str, str, str]:
    """Valida esquema http/https y host público. Devuelve (scheme, netloc, hostname)."""
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()
    if scheme not in ("http", "https") or not parsed.netloc or not parsed.hostname:
        raise ValueError(f"Esquema o URL no permitida/inválida: {url}")
    if not es_host_publico(parsed.hostname):
        raise ValueError(f"Host privado, local o no resoluble bloqueado por seguridad: {parsed.hostname}")
    return scheme, parsed.netloc, parsed.hostname


class RedirectSeguroHandler(urllib.request.HTTPRedirectHandler):
    """Valida cada salto de redirección HTTP contra la política SSRF antes de conectar."""

    def __init__(self, max_redirecciones: int = MAX_REDIRECCIONES):
        super().__init__()
        self.max_redirecciones = max_redirecciones

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        saltos = getattr(req, "_saltos_ssrf", 0) + 1
        if saltos > self.max_redirecciones:
            raise urllib.error.HTTPError(newurl, code, "Demasiadas redirecciones", headers, fp)
        validar_url_publica(newurl)
        nueva_req = super().redirect_request(req, fp, code, msg, headers, newurl)
        if nueva_req is not None:
            nueva_req._saltos_ssrf = saltos
        return nueva_req


def abrir_url_segura(req: urllib.request.Request, timeout: int = 8):
    """Abre una URL validando el destino inicial y cada redirección HTTP."""
    validar_url_publica(req.full_url)
    opener = urllib.request.build_opener(RedirectSeguroHandler())
    return opener.open(req, timeout=timeout)


def evaluar_reglas_robots(contenido_robots: str, ruta: str, user_agent: str = "MalditoATSBot") -> bool:
    """
    Evalúa `robots.txt` con semántica RFC 9309:
    - Tolera líneas en blanco dentro de un grupo User-agent.
    - Selecciona los grupos que coincidan con `user_agent` o `*`.
    - Usa coincidencia por prefijo más largo; en empate gana Disallow.
    """
    ua_lower = user_agent.lower()
    grupos: list[tuple[list[str], list[tuple[str, str]]]] = []
    agentes_actuales: list[str] = []
    reglas_actuales: list[tuple[str, str]] = []
    en_reglas = False

    for linea_raw in contenido_robots.splitlines():
        linea = linea_raw.split("#", 1)[0].strip()
        if not linea or ":" not in linea:
            continue
        clave, valor = [p.strip() for p in linea.split(":", 1)]
        clave_l = clave.lower()
        if clave_l == "user-agent":
            if en_reglas:
                grupos.append((agentes_actuales, reglas_actuales))
                agentes_actuales = []
                reglas_actuales = []
                en_reglas = False
            if valor:
                agentes_actuales.append(valor.lower())
        elif clave_l in {"allow", "disallow"}:
            if agentes_actuales:
                en_reglas = True
                reglas_actuales.append((clave_l, valor))

    if agentes_actuales:
        grupos.append((agentes_actuales, reglas_actuales))

    reglas_aplicables: list[tuple[str, str]] = []
    for agentes, reglas in grupos:
        if any(ag == "*" or ag in ua_lower for ag in agentes):
            reglas_aplicables.extend(reglas)

    mejor_len = -1
    permitido = True
    for directiva, patron in reglas_aplicables:
        if patron == "":
            continue
        prefijo = patron.split("*", 1)[0].rstrip("$")
        if ruta.startswith(prefijo):
            longitud = len(patron)
            if longitud > mejor_len:
                mejor_len = longitud
                permitido = directiva == "allow"
            elif longitud == mejor_len and directiva == "disallow":
                permitido = False

    return permitido


def verificar_acceso(url: str, user_agent: str = "MalditoATSBot") -> bool:
    """Verifica esquema, host público, saltos de redirección y política robots.txt."""
    try:
        scheme, netloc, _ = validar_url_publica(url)
    except ValueError as err:
        print(f"Error: {err}", file=sys.stderr)
        return False

    parsed = urlparse(url)
    url_robots = f"{scheme}://{netloc}/robots.txt"
    ruta = parsed.path or "/"
    if parsed.query:
        ruta = f"{ruta}?{parsed.query}"

    req = urllib.request.Request(url_robots, headers={"User-Agent": user_agent})
    try:
        with abrir_url_segura(req, timeout=8) as resp:
            cuerpo = resp.read(MAX_ROBOTS_BYTES).decode("utf-8", errors="replace")
            return evaluar_reglas_robots(cuerpo, ruta, user_agent=user_agent)
    except urllib.error.HTTPError as err:
        if err.code == 404:
            return True
        return False
    except Exception:
        return False


def main():
    parser = argparse.ArgumentParser(description="Verificador de robots.txt - Maldito ATS")
    parser.add_argument("url", help="URL a verificar")
    parser.add_argument("--user-agent", default="MalditoATSBot", help="User-Agent a simular")

    args = parser.parse_args()
    permitido = verificar_acceso(args.url, args.user_agent)
    if permitido:
        print(f"✅ Acceso permitido a {args.url}")
        sys.exit(0)
    else:
        print(f"⛔ Acceso bloqueado por robots.txt o validación SSRF para {args.url}")
        sys.exit(1)


if __name__ == "__main__":
    main()
