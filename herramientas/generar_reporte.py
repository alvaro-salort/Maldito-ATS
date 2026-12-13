#!/usr/bin/env python3
"""
Generador de Dashboard HTML de Postulaciones - Maldito ATS

Lee `registro_postulaciones.csv` (y opcionalmente `buscador_empleos/empleos_vistos.json`)
para construir un reporte HTML5 autocontenido y offline (`reporte_postulaciones.html`).

Uso:
    python3 herramientas/generar_reporte.py
    python3 herramientas/generar_reporte.py --csv registro_postulaciones.csv --salida reporte_postulaciones.html
"""

import argparse
import csv
import datetime
import html
import json
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

RAIZ = Path(__file__).resolve().parent.parent
CSV_DEFECTO = RAIZ / "registro_postulaciones.csv"
VISTOS_DEFECTO = RAIZ / "buscador_empleos" / "empleos_vistos.json"
SALIDA_DEFECTO = RAIZ / "reporte_postulaciones.html"

ORDEN_ESTADOS = [
    "borrador",
    "postulado",
    "en_proceso",
    "entrevista_tecnica",
    "oferta",
    "rechazado",
    "descartado",
]


def _esc(valor: object) -> str:
    return html.escape("" if valor is None else str(valor), quote=True)


def _enlace_seguro(url: str) -> str:
    """Permite solo enlaces http/https o rutas relativas locales seguras."""
    url = (url or "").strip()
    if not url:
        return ""
    parsed = urlparse(url)
    if parsed.scheme:
        return url if parsed.scheme.lower() in {"http", "https"} else ""
    if url.startswith(("//", "\\")):
        return ""
    return url


def cargar_postulaciones(ruta_csv: Path) -> list[dict[str, str]]:
    """Carga filas desde el CSV de seguimiento. Devuelve lista vacía si no existe."""
    if not ruta_csv.exists():
        return []
    filas: list[dict[str, str]] = []
    with open(ruta_csv, mode="r", encoding="utf-8", errors="replace", newline="") as f:
        lector = csv.DictReader(f)
        for fila in lector:
            limpia = {
                (k.strip().lower() if k else ""): (v.strip() if v else "")
                for k, v in fila.items()
                if k is not None
            }
            if any(limpia.values()):
                filas.append(limpia)
    return filas


def cargar_total_vistos(ruta_vistos: Path) -> int:
    """Devuelve cantidad de vacantes registradas en empleos_vistos.json."""
    if not ruta_vistos.exists():
        return 0
    try:
        data = json.loads(ruta_vistos.read_text(encoding="utf-8"))
        vistos = data.get("vistos", {})
        return len(vistos) if isinstance(vistos, dict) else 0
    except Exception:
        return 0


def calcular_metricas(filas: list[dict[str, str]], total_vistos: int = 0) -> dict:
    """Calcula métricas del embudo de búsqueda laboral."""
    por_estado: Counter[str] = Counter()
    por_modalidad: Counter[str] = Counter()

    for fila in filas:
        estado = (fila.get("estado") or "postulado").lower()
        modalidad = fila.get("modalidad") or "Sin especificar"
        por_estado[estado] += 1
        por_modalidad[modalidad] += 1

    total = len(filas)
    enviadas = sum(
        por_estado[e]
        for e in ("postulado", "en_proceso", "entrevista_tecnica", "oferta", "rechazado")
    )
    con_respuesta = sum(
        por_estado[e] for e in ("en_proceso", "entrevista_tecnica", "oferta", "rechazado")
    )
    entrevistas = por_estado["entrevista_tecnica"] + por_estado["oferta"]

    tasa_respuesta = round((con_respuesta / enviadas) * 100, 1) if enviadas else 0.0
    tasa_entrevista = round((entrevistas / enviadas) * 100, 1) if enviadas else 0.0

    return {
        "total": total,
        "enviadas": enviadas,
        "con_respuesta": con_respuesta,
        "entrevistas": entrevistas,
        "ofertas": por_estado["oferta"],
        "tasa_respuesta": tasa_respuesta,
        "tasa_entrevista": tasa_entrevista,
        "total_vistos": total_vistos,
        "por_estado": dict(por_estado),
        "por_modalidad": dict(por_modalidad),
    }


def renderizar_html(filas: list[dict[str, str]], metricas: dict) -> str:
    """Genera el dashboard HTML5 autocontenido."""
    fecha_hoy = datetime.date.today().isoformat()

    tarjetas_estados = []
    todos_estados = list(dict.fromkeys(ORDEN_ESTADOS + list(metricas["por_estado"].keys())))
    for estado in todos_estados:
        cnt = metricas["por_estado"].get(estado, 0)
        if cnt > 0 or estado in ORDEN_ESTADOS:
            tarjetas_estados.append(
                f"<div class='pill'><span class='pill-k'>{_esc(estado)}</span>"
                f"<span class='pill-v'>{cnt}</span></div>"
            )

    barras_modalidad = []
    max_mod = max(metricas["por_modalidad"].values(), default=1)
    for mod, cnt in sorted(metricas["por_modalidad"].items(), key=lambda x: (-x[1], x[0])):
        ancho = int((cnt / max_mod) * 100) if max_mod else 0
        barras_modalidad.append(
            f"<div class='bar-row'><span>{_esc(mod)}</span>"
            f"<div class='bar-track'><div class='bar-fill' style='width:{ancho}%'></div></div>"
            f"<strong>{cnt}</strong></div>"
        )
    if not barras_modalidad:
        barras_modalidad.append("<p class='muted'>Sin postulaciones registradas todavía.</p>")

    filas_html = []
    for fila in reversed(filas):
        estado = (fila.get("estado") or "postulado").lower()
        empresa = _esc(fila.get("empresa", ""))
        puesto = _esc(fila.get("puesto", ""))
        ubicacion = _esc(fila.get("ubicacion", ""))
        modalidad = _esc(fila.get("modalidad", ""))
        sueldo = _esc(fila.get("sueldo_estimado", ""))
        fit = _esc(fila.get("fit", ""))
        fecha = _esc(fila.get("fecha", ""))
        notas = _esc(fila.get("notas", ""))

        enlace = _enlace_seguro(fila.get("enlace", ""))
        cv_link = _enlace_seguro(fila.get("cv", ""))
        carta_link = _enlace_seguro(fila.get("carta", ""))

        links = []
        if enlace:
            links.append(f"<a href='{_esc(enlace)}' target='_blank' rel='noopener noreferrer'>Aviso</a>")
        if cv_link:
            links.append(f"<a href='{_esc(cv_link)}'>CV</a>")
        if carta_link:
            links.append(f"<a href='{_esc(carta_link)}'>Carta</a>")
        docs_html = " · ".join(links) if links else "<span class='muted'>—</span>"

        filas_html.append(
            f"<tr data-estado='{_esc(estado)}'>"
            f"<td>{fecha}</td>"
            f"<td><strong>{empresa}</strong></td>"
            f"<td>{puesto}</td>"
            f"<td>{ubicacion}</td>"
            f"<td>{modalidad}</td>"
            f"<td>{sueldo}</td>"
            f"<td>{fit}</td>"
            f"<td><span class='badge badge-{_esc(estado)}'>{_esc(estado)}</span></td>"
            f"<td>{docs_html}</td>"
            f"<td>{notas}</td>"
            f"</tr>"
        )

    cuerpo_tabla = (
        "\n".join(filas_html)
        if filas_html
        else "<tr><td colspan='10' class='muted center'>Sin registros en registro_postulaciones.csv. Usá /resultado o /postular para empezar.</td></tr>"
    )

    opciones_estado = "".join(
        f"<option value='{_esc(e)}'>{_esc(e)}</option>" for e in todos_estados
    )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Maldito ATS — Dashboard de Postulaciones</title>
  <style>
    :root {{ color-scheme: light dark; --bg: #f8fafc; --card: #ffffff; --fg: #0f172a; --muted: #64748b; --border: #e2e8f0; --accent: #1d4ed8; }}
    @media (prefers-color-scheme: dark) {{
      :root {{ --bg: #0f172a; --card: #1e293b; --fg: #f1f5f9; --muted: #94a3b8; --border: #334155; --accent: #60a5fa; }}
    }}
    * {{ box-sizing: border-box; }}
    body {{ font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--fg); margin: 0; padding: 24px; line-height: 1.45; }}
    .wrap {{ max-width: 1200px; margin: 0 auto; }}
    header {{ display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 8px; margin-bottom: 20px; }}
    h1 {{ margin: 0; font-size: 1.5rem; }}
    .muted {{ color: var(--muted); font-size: 0.9rem; }}
    .center {{ text-align: center; padding: 24px; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin-bottom: 18px; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }}
    .kpi-v {{ font-size: 1.65rem; font-weight: 700; display: block; }}
    .kpi-k {{ color: var(--muted); font-size: 0.85rem; }}
    .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 12px; margin-bottom: 18px; }}
    .pills {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }}
    .pill {{ border: 1px solid var(--border); border-radius: 999px; padding: 4px 10px; font-size: 0.85rem; display: flex; gap: 6px; }}
    .pill-v {{ font-weight: 700; }}
    .bar-row {{ display: grid; grid-template-columns: 140px 1fr 32px; align-items: center; gap: 8px; margin: 6px 0; font-size: 0.9rem; }}
    .bar-track {{ background: var(--border); height: 8px; border-radius: 999px; overflow: hidden; }}
    .bar-fill {{ background: var(--accent); height: 100%; }}
    .filters {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 12px; }}
    input, select {{ padding: 7px 10px; border: 1px solid var(--border); border-radius: 8px; background: var(--card); color: var(--fg); }}
    .table-wrap {{ overflow-x: auto; background: var(--card); border: 1px solid var(--border); border-radius: 10px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
    th, td {{ padding: 10px 12px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }}
    th {{ font-size: 0.8rem; text-transform: uppercase; color: var(--muted); }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .badge {{ display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.78rem; border: 1px solid var(--border); }}
    .badge-oferta {{ background: #dcfce7; color: #166534; }}
    .badge-entrevista_tecnica, .badge-en_proceso {{ background: #dbeafe; color: #1e40af; }}
    .badge-rechazado {{ background: #fee2e2; color: #991b1b; }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <h1>Dashboard de Búsqueda Laboral — Maldito ATS</h1>
      <span class="muted">Actualizado: {fecha_hoy} · Vacantes exploradas: {metricas['total_vistos']}</span>
    </header>

    <section class="kpis">
      <div class="card"><span class="kpi-k">Postulaciones Totales</span><span class="kpi-v">{metricas['total']}</span></div>
      <div class="card"><span class="kpi-k">Enviadas Activas</span><span class="kpi-v">{metricas['enviadas']}</span></div>
      <div class="card"><span class="kpi-k">Tasa de Respuesta</span><span class="kpi-v">{metricas['tasa_respuesta']}%</span></div>
      <div class="card"><span class="kpi-k">Tasa a Entrevista</span><span class="kpi-v">{metricas['tasa_entrevista']}%</span></div>
      <div class="card"><span class="kpi-k">Ofertas Recibidas</span><span class="kpi-v">{metricas['ofertas']}</span></div>
    </section>

    <section class="grid-2">
      <div class="card">
        <strong>Embudo por Estado</strong>
        <div class="pills">{''.join(tarjetas_estados)}</div>
      </div>
      <div class="card">
        <strong>Distribución por Modalidad</strong>
        {''.join(barras_modalidad)}
      </div>
    </section>

    <section class="filters">
      <input id="q" type="search" placeholder="Filtrar por empresa, puesto o notas...">
      <select id="f-estado">
        <option value="">Todos los estados</option>
        {opciones_estado}
      </select>
    </section>

    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Fecha</th><th>Empresa</th><th>Puesto</th><th>Ubicación</th>
            <th>Modalidad</th><th>Sueldo</th><th>Fit</th><th>Estado</th><th>Archivos</th><th>Notas</th>
          </tr>
        </thead>
        <tbody id="tbody">
          {cuerpo_tabla}
        </tbody>
      </table>
    </div>
  </div>
  <script>
    const q = document.getElementById('q');
    const f = document.getElementById('f-estado');
    const rows = Array.from(document.querySelectorAll('#tbody tr[data-estado]'));
    function filtrar() {{
      const texto = q.value.toLowerCase();
      const est = f.value;
      for (const r of rows) {{
        const okEst = !est || r.dataset.estado === est;
        const okTxt = !texto || r.textContent.toLowerCase().includes(texto);
        r.style.display = (okEst && okTxt) ? '' : 'none';
      }}
    }}
    q.addEventListener('input', filtrar);
    f.addEventListener('change', filtrar);
  </script>
</body>
</html>
"""


def generar_reporte(
    ruta_csv: Path = CSV_DEFECTO,
    ruta_vistos: Path = VISTOS_DEFECTO,
    ruta_salida: Path = SALIDA_DEFECTO,
) -> dict:
    """Lee las fuentes de seguimiento y escribe el HTML en `ruta_salida`."""
    filas = cargar_postulaciones(ruta_csv)
    vistos = cargar_total_vistos(ruta_vistos)
    metricas = calcular_metricas(filas, total_vistos=vistos)
    contenido = renderizar_html(filas, metricas)
    ruta_salida.write_text(contenido, encoding="utf-8")
    return metricas


def main():
    parser = argparse.ArgumentParser(description="Generador de Dashboard HTML - Maldito ATS")
    parser.add_argument("--csv", type=Path, default=CSV_DEFECTO, help="Ruta a registro_postulaciones.csv")
    parser.add_argument("--vistos", type=Path, default=VISTOS_DEFECTO, help="Ruta a empleos_vistos.json")
    parser.add_argument("--salida", type=Path, default=SALIDA_DEFECTO, help="Archivo HTML de salida")
    args = parser.parse_args()

    metricas = generar_reporte(args.csv, args.vistos, args.salida)
    print(f"✅ Reporte generado en {args.salida} ({metricas['total']} postulaciones, respuesta {metricas['tasa_respuesta']}%).")


if __name__ == "__main__":
    main()
