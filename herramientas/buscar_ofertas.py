#!/usr/bin/env python3
"""
Buscador Determinístico de Ofertas (APIs Públicas LATAM y Remoto USD) - Maldito ATS

Consulta feeds JSON públicos oficiales (Get on Board, Remotive, RemoteOK),
filtra por recencia y palabras clave, deduplica contra `empleos_vistos.json`
y `registro_postulaciones.csv`, y detecta publicaciones repetidas por empresa.

Uso:
    python3 herramientas/buscar_ofertas.py "python backend" --dias 14 --limite 15
    python3 herramientas/buscar_ofertas.py "data engineer" --portales getonbrd,remotive --guardar --json
"""

import argparse
import csv
import datetime
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from herramientas.verificar_robots import es_host_publico  # noqa: E402

VISTOS_DEFECTO = RAIZ / "buscador_empleos" / "empleos_vistos.json"
TRACKER_DEFECTO = RAIZ / "registro_postulaciones.csv"
PORTALES_SOPORTADOS = ("getonbrd", "remotive", "remoteok")


def _fetch_json(url: str, timeout: int = 12) -> object:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
        raise ValueError(f"URL inválida: {url}")
    if not es_host_publico(parsed.hostname):
        raise ValueError(f"Host bloqueado por política SSRF: {parsed.hostname}")

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "MalditoATS/2.0 (+https://github.com/alvaro-salort/Maldito-ATS)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _parsear_fecha(valor: object) -> datetime.date | None:
    if not valor:
        return None
    if isinstance(valor, (int, float)):
        try:
            return datetime.datetime.fromtimestamp(float(valor), tz=datetime.timezone.utc).date()
        except Exception:
            return None
    texto = str(valor).strip()
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%SZ"):
        try:
            return datetime.datetime.strptime(texto[:19], fmt).date()
        except ValueError:
            continue
    try:
        return datetime.date.fromisoformat(texto[:10])
    except ValueError:
        return None


def normalizar_getonbrd(payload: dict) -> list[dict]:
    ofertas = []
    for item in payload.get("data", []) if isinstance(payload, dict) else []:
        attrs = item.get("attributes", {}) if isinstance(item, dict) else {}
        links = item.get("links", {}) if isinstance(item, dict) else {}
        comp_data = attrs.get("company", {}).get("data", {}).get("attributes", {}) if isinstance(attrs.get("company"), dict) else {}
        min_sal = attrs.get("min_salary")
        max_sal = attrs.get("max_salary")
        salario = ""
        if min_sal or max_sal:
            salario = f"USD {min_sal or '?'} - {max_sal or '?'}"
        paises = ", ".join(attrs.get("countries") or [])
        ofertas.append(
            {
                "titulo": str(attrs.get("title", "")).strip(),
                "empresa": str(comp_data.get("name") or attrs.get("company_name") or "Sin especificar").strip(),
                "ubicacion": paises or ("Remoto" if attrs.get("remote") else "LATAM"),
                "remoto": bool(attrs.get("remote", False)),
                "salario": salario,
                "fecha": _parsear_fecha(attrs.get("published_at")),
                "url": str(links.get("public_url") or "").strip(),
                "portal": "busqueda-getonbrd",
            }
        )
    return [o for o in ofertas if o["titulo"] and o["url"]]


def normalizar_remotive(payload: dict) -> list[dict]:
    ofertas = []
    for item in payload.get("jobs", []) if isinstance(payload, dict) else []:
        ofertas.append(
            {
                "titulo": str(item.get("title", "")).strip(),
                "empresa": str(item.get("company_name", "Sin especificar")).strip(),
                "ubicacion": str(item.get("candidate_required_location", "Remoto")).strip(),
                "remoto": True,
                "salario": str(item.get("salary", "")).strip(),
                "fecha": _parsear_fecha(item.get("publication_date")),
                "url": str(item.get("url", "")).strip(),
                "portal": "busqueda-remota",
            }
        )
    return [o for o in ofertas if o["titulo"] and o["url"]]


def normalizar_remoteok(payload: list, query: str) -> list[dict]:
    terminos = [t for t in query.lower().split() if t]
    ofertas = []
    for item in payload if isinstance(payload, list) else []:
        if not isinstance(item, dict) or not item.get("position"):
            continue
        blob = " ".join(
            [
                str(item.get("position", "")),
                str(item.get("company", "")),
                " ".join(str(t) for t in (item.get("tags") or [])),
            ]
        ).lower()
        if terminos and not all(t in blob for t in terminos):
            continue
        s_min, s_max = item.get("salary_min"), item.get("salary_max")
        salario = f"USD {s_min} - {s_max}" if (s_min or s_max) else ""
        ofertas.append(
            {
                "titulo": str(item.get("position", "")).strip(),
                "empresa": str(item.get("company", "Sin especificar")).strip(),
                "ubicacion": str(item.get("location") or "Remoto Global").strip(),
                "remoto": True,
                "salario": salario,
                "fecha": _parsear_fecha(item.get("date") or item.get("epoch")),
                "url": str(item.get("url", "")).strip(),
                "portal": "busqueda-remota",
            }
        )
    return [o for o in ofertas if o["titulo"] and o["url"]]


def cargar_vistos(ruta: Path) -> dict:
    if not ruta.exists():
        return {"vistos": {}}
    try:
        data = json.loads(ruta.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("vistos"), dict):
            return data
    except Exception:
        pass
    return {"vistos": {}}


def cargar_postuladas(ruta: Path) -> set[tuple[str, str]]:
    pares: set[tuple[str, str]] = set()
    if not ruta.exists():
        return pares
    with open(ruta, mode="r", encoding="utf-8", errors="replace", newline="") as f:
        for fila in csv.DictReader(f):
            emp = (fila.get("empresa") or "").strip().lower()
            puesto = (fila.get("puesto") or "").strip().lower()
            if emp and puesto:
                pares.add((emp, puesto))
    return pares


def filtrar_y_deduplicar(
    ofertas: list[dict],
    vistos_data: dict,
    postuladas: set[tuple[str, str]],
    dias: int = 14,
    hoy: datetime.date | None = None,
) -> list[dict]:
    fecha_ref = hoy or datetime.date.today()
    corte = fecha_ref - datetime.timedelta(days=dias)
    vistos = vistos_data.get("vistos", {})
    claves_vistas = {
        (str(v.get("empresa", "")).lower(), str(v.get("titulo", "")).lower())
        for v in vistos.values()
        if isinstance(v, dict)
    }

    nuevas: list[dict] = []
    vistas_en_corrida: set[str] = set()
    conteo_masivo: dict[tuple[str, str], int] = {}

    for o in ofertas:
        if o["fecha"] is not None and o["fecha"] < corte:
            continue
        url = o["url"]
        par = (o["empresa"].lower(), o["titulo"].lower())
        if url in vistos or url in vistas_en_corrida or par in vistos_claves_or(claves_vistas, postuladas):
            continue
        vistas_en_corrida.add(url)
        conteo_masivo[par] = conteo_masivo.get(par, 0) + 1
        copia = dict(o)
        copia["fecha"] = o["fecha"].isoformat() if isinstance(o["fecha"], datetime.date) else ""
        nuevas.append(copia)

    return nuevas


def vistos_claves_or(claves_vistas: set[tuple[str, str]], postuladas: set[tuple[str, str]]) -> set[tuple[str, str]]:
    return claves_vistas | postuladas


def consultar_portales(query: str, portales: list[str], limite: int = 20) -> tuple[list[dict], list[str]]:
    resultados: list[dict] = []
    errores: list[str] = []
    q_enc = urllib.parse.quote_plus(query)

    for portal in portales:
        try:
            if portal == "getonbrd":
                url = f"https://www.getonbrd.com/api/v0/search/jobs?query={q_enc}&per_page={limite}&page=1"
                resultados.extend(normalizar_getonbrd(_fetch_json(url)))
            elif portal == "remotive":
                url = f"https://remotive.com/api/remote-jobs?search={q_enc}&limit={limite}"
                resultados.extend(normalizar_remotive(_fetch_json(url)))
            elif portal == "remoteok":
                url = "https://remoteok.com/api"
                resultados.extend(normalizar_remoteok(_fetch_json(url), query)[:limite])
        except Exception as exc:
            errores.append(f"{portal}: {exc}")

    return resultados, errores


def guardar_vistos(ruta: Path, vistos_data: dict, nuevas: list[dict]) -> None:
    hoy_str = datetime.date.today().isoformat()
    vistos = vistos_data.setdefault("vistos", {})
    for item in nuevas:
        vistos[item["url"]] = {
            "titulo": item["titulo"],
            "empresa": item["empresa"],
            "ubicacion": item["ubicacion"],
            "salario": item["salario"],
            "fecha_publicacion": item["fecha"],
            "fecha_visto": hoy_str,
            "portal": item["portal"],
            "estado": "nueva",
            "url": item["url"],
        }
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(vistos_data, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Buscador determinístico de ofertas LATAM/Remoto - Maldito ATS")
    parser.add_argument("query", help="Términos de búsqueda (ej. 'python backend')")
    parser.add_argument("--portales", default="getonbrd,remotive,remoteok", help="Portales separados por coma")
    parser.add_argument("--dias", type=int, default=14, help="Antigüedad máxima en días (default: 14)")
    parser.add_argument("--limite", type=int, default=20, help="Límite por portal")
    parser.add_argument("--guardar", action="store_true", help="Persistir nuevas ofertas en empleos_vistos.json")
    parser.add_argument("--archivo-vistos", type=Path, default=VISTOS_DEFECTO)
    parser.add_argument("--archivo-tracker", type=Path, default=TRACKER_DEFECTO)
    parser.add_argument("--json", action="store_true", help="Emitir salida JSON")
    args = parser.parse_args()

    portales = [p.strip().lower() for p in args.portales.split(",") if p.strip()]
    invalidos = [p for p in portales if p not in PORTALES_SOPORTADOS]
    if invalidos:
        print(f"Portales no soportados: {', '.join(invalidos)}. Opciones: {', '.join(PORTALES_SOPORTADOS)}", file=sys.stderr)
        sys.exit(1)

    crudos, errores = consultar_portales(args.query, portales, limite=args.limite)
    vistos_data = cargar_vistos(args.archivo_vistos)
    postuladas = cargar_postuladas(args.archivo_tracker)
    nuevas = filtrar_y_deduplicar(crudos, vistos_data, postuladas, dias=args.dias)

    if args.guardar and nuevas:
        guardar_vistos(args.archivo_vistos, vistos_data, nuevas)

    if args.json:
        print(json.dumps({"query": args.query, "total": len(nuevas), "ofertas": nuevas, "errores": errores}, ensure_ascii=False, indent=2))
        return

    print(f"=== Ofertas nuevas para '{args.query}': {len(nuevas)} ===")
    for i, o in enumerate(nuevas, 1):
        sal = f" | {o['salario']}" if o["salario"] else ""
        print(f"{i}. {o['titulo']} — {o['empresa']} ({o['ubicacion']}{sal}) [{o['portal']}]\n   {o['url']}")
    if errores:
        print("\nAdvertencias:", file=sys.stderr)
        for e in errores:
            print(f"  - {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
