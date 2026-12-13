import datetime
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from herramientas.buscar_ofertas import (
    cargar_postuladas,
    cargar_vistos,
    consultar_portales,
    filtrar_y_deduplicar,
    guardar_vistos,
    normalizar_getonbrd,
    normalizar_remoteok,
    normalizar_remotive,
)


class TestBuscarOfertas(unittest.TestCase):
    def test_normalizadores_y_deduplicacion(self):
        hoy = datetime.date(2026, 12, 13)
        getonbrd_payload = {
            "data": [
                {
                    "attributes": {
                        "title": "Backend Python Engineer",
                        "company": {"data": {"attributes": {"name": "Fintech AR"}}},
                        "countries": ["Argentina"],
                        "remote": True,
                        "min_salary": 3500,
                        "max_salary": 5000,
                        "published_at": "2026-12-10T12:00:00Z",
                    },
                    "links": {"public_url": "https://www.getonbrd.com/jobs/backend-python"},
                },
                {
                    "attributes": {
                        "title": "Aviso Viejo",
                        "company": {"data": {"attributes": {"name": "Vieja SA"}}},
                        "published_at": "2026-10-01T12:00:00Z",
                    },
                    "links": {"public_url": "https://www.getonbrd.com/jobs/viejo"},
                },
            ]
        }
        remotive_payload = {
            "jobs": [
                {
                    "title": "Senior Python Developer",
                    "company_name": "Remote Corp",
                    "candidate_required_location": "LATAM",
                    "salary": "$4,500",
                    "publication_date": "2026-12-11T10:00:00",
                    "url": "https://remotive.com/remote-jobs/python-dev",
                }
            ]
        }
        remoteok_payload = [
            {"legal": "header"},
            {
                "position": "Python Go Engineer",
                "company": "GlobalTech",
                "tags": ["python", "go"],
                "date": "2026-12-12T00:00:00Z",
                "url": "https://remoteok.com/jobs/123",
            },
        ]

        ofertas = (
            normalizar_getonbrd(getonbrd_payload)
            + normalizar_remotive(remotive_payload)
            + normalizar_remoteok(remoteok_payload, "python")
        )
        self.assertEqual(len(ofertas), 4)

        with tempfile.TemporaryDirectory() as tmp:
            vistos_path = Path(tmp) / "vistos.json"
            vistos_path.write_text(
                json.dumps({"vistos": {"https://remoteok.com/jobs/123": {"titulo": "Python Go Engineer", "empresa": "GlobalTech"}}}),
                encoding="utf-8",
            )
            tracker_path = Path(tmp) / "reg.csv"
            tracker_path.write_text("empresa,puesto\nRemote Corp,Senior Python Developer\n", encoding="utf-8")

            vistos = cargar_vistos(vistos_path)
            postuladas = cargar_postuladas(tracker_path)
            nuevas = filtrar_y_deduplicar(ofertas, vistos, postuladas, dias=14, hoy=hoy)

            self.assertEqual(len(nuevas), 1)
            self.assertEqual(nuevas[0]["empresa"], "Fintech AR")

            guardar_vistos(vistos_path, vistos, nuevas)
            reloaded = cargar_vistos(vistos_path)
            self.assertIn("https://www.getonbrd.com/jobs/backend-python", reloaded["vistos"])

    def test_tolera_fallo_de_un_portal(self):
        def fake_fetch(url: str):
            if "getonbrd" in url:
                raise RuntimeError("timeout simulado")
            return {
                "jobs": [
                    {
                        "title": "Backend Go",
                        "company_name": "Acme",
                        "publication_date": datetime.date.today().isoformat(),
                        "url": "https://remotive.com/jobs/go",
                    }
                ]
            }

        with patch("herramientas.buscar_ofertas._fetch_json", side_effect=fake_fetch):
            resultados, errores = consultar_portales("go", ["getonbrd", "remotive"])
        self.assertEqual(len(resultados), 1)
        self.assertEqual(len(errores), 1)


if __name__ == "__main__":
    unittest.main()
