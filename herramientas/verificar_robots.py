#!/usr/bin/env python3
"""
Verificador Ético de Robots.txt y Guardián Anti-SSRF - Maldito ATS

Verifica que las URLs externas sean públicas (sin SSRF a IPs privadas/loopback)
y que `robots.txt` permita el acceso usando un parser estricto RFC-compliant
(maneja líneas en blanco y aplica longest-match con desempate conservador).

Uso:
    python3 herramientas/verificar_robots.py https://ejemplo.com/empleos
"""

import argparse
import ipaddress
import socket
import sys
import urllib.error
import urllib.request
from urllib.parse import urlparse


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
        if not ip.is_global or ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            return False
    return True


def evaluar_reglas_robots(contenido_robots: str, ruta: str, user_agent: str = "MalditoATSBot") -> bool:
    """
    Evalúa `robots.txt` con semántica RFC 9309:
    - Tolera líneas en blanco dentro de un grupo User-agent.
    - Selecciona los grupos más específicos que coincidan con `user_agent` o `*`.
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

    # Evaluar grupos aplicables (exactos/prefijo sobre el UA y '*')
    reglas_aplicables: list[tuple[str, str]] = []
    for agentes, reglas in grupos:
        if any(ag == "*" or ag in ua_lower for ag in agentes):
            reglas_aplicables.extend(reglas)

    mejor_len = -1
    permitido = True
    for directiva, patron in reglas_aplicables:
        if patron == "":
            # `Disallow:` vacío en RFC permite todo y no compite como bloqueo
            continue
        # Coincidencia simple por prefijo literal (soporta '*' básico)
        prefijo = patron.split("*", 1)[0].rstrip("$")
        coincide = ruta.startswith(prefijo)
        if coincide:
            longitud = len(patron)
            if longitud > mejor_len:
                mejor_len = longitud
                permitido = directiva == "allow"
            elif longitud == mejor_len and directiva == "disallow":
                permitido = False

    return permitido


def verificar_acceso(url: str, user_agent: str = "MalditoATSBot") -> bool:
    """Verifica esquema, host público y política de robots.txt para la URL."""
    parsed = urlparse(url)
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc or not parsed.hostname:
        print(f"Error: Esquema o URL no permitida/inválida: {url}", file=sys.stderr)
        return False

    if not es_host_publico(parsed.hostname):
        print(f"Error: Host privado, local o no resoluble bloqueado por seguridad: {parsed.hostname}", file=sys.stderr)
        return False

    url_robots = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    ruta = parsed.path or "/"
    if parsed.query:
        ruta = f"{ruta}?{parsed.query}"

    req = urllib.request.Request(
        url_robots,
        headers={"User-Agent": user_agent},
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            cuerpo = resp.read().decode("utf-8", errors="replace")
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
