import io
import urllib.error
import urllib.request
import unittest
from unittest.mock import patch

from herramientas.verificar_robots import (
    RedirectSeguroHandler,
    es_host_publico,
    evaluar_reglas_robots,
    verificar_acceso,
)


class TestVerificarRobotsSeguridad(unittest.TestCase):
    def test_esquemas_inseguros_rechazados(self):
        urls_inseguras = [
            "file:///etc/passwd",
            "ftp://servidor.com/archivo",
            "gopher://sitio.com",
            "javascript:alert(1)",
            "data:text/html;base64,PHNjcmlwdD5hbGVydCgxKTwvc2NyaXB0Pg==",
            "///etc/passwd",
            "relative/path/file.txt",
        ]
        for url in urls_inseguras:
            with self.subTest(url=url):
                self.assertFalse(verificar_acceso(url))

    def test_bloquea_hosts_privados_y_loopback_ssrf(self):
        for host in ["localhost", "127.0.0.1", "169.254.169.254", "10.0.0.5", "192.168.1.1", "::1"]:
            with self.subTest(host=host):
                self.assertFalse(es_host_publico(host))
                self.assertFalse(verificar_acceso(f"http://{host}/robots.txt"))

    def test_dns_que_resuelve_a_ip_privada_bloqueado(self):
        with patch("socket.getaddrinfo", return_value=[(2, 1, 6, "", ("10.1.2.3", 0))]):
            self.assertFalse(es_host_publico("intranet.ejemplo.com"))

    def test_redireccion_a_ip_privada_bloqueada(self):
        handler = RedirectSeguroHandler()
        req = urllib.request.Request("https://ejemplo.com/robots.txt")
        with self.assertRaises(ValueError):
            handler.redirect_request(
                req, io.BytesIO(), 302, "Found", {}, "http://127.0.0.1:8080/admin"
            )
        with self.assertRaises(ValueError):
            handler.redirect_request(
                req, io.BytesIO(), 301, "Moved", {}, "file:///etc/passwd"
            )

    def test_robots_con_lineas_en_blanco_y_longest_match(self):
        robots_txt = """
        User-agent: *

        Allow: /
        Disallow: /empleos/privado/
        Allow: /empleos/privado/publico
        """
        self.assertTrue(evaluar_reglas_robots(robots_txt, "/empleos/buscar"))
        self.assertFalse(evaluar_reglas_robots(robots_txt, "/empleos/privado/123"))
        self.assertTrue(evaluar_reglas_robots(robots_txt, "/empleos/privado/publico"))


if __name__ == "__main__":
    unittest.main()
