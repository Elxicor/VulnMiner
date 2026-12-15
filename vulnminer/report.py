"""RF09: reportes JSON y HTML y resumen en consola."""
import json, html
from pathlib import Path
from .taxonomy import CATEGORIES

def write_json(res, path):
    Path(path).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

def console_summary(res, files):
    L = ["=" * 40, "VULNMINER - SECURITY SCAN", "=" * 40,
         f"Proyecto: {res['proyecto']}", f"Microservicios identificados: {len(res['microservicios'])}",
         f"Archivos analizados: {res['archivos_analizados']}", f"Hallazgos potenciales: {len(res['hallazgos'])}"]
    for f in res["hallazgos"]:
        L += ["-" * 40, f["id"].replace("HALLAZGO-", "HALLAZGO "), "-" * 40,
              f"Servicio: {f['servicio']}", f"Archivo: {f['archivo']}", f"Linea: {f['linea']}",
              f"OWASP Top 10: {', '.join(f['owasp_top10_2025']) or 'N/A'}",
              f"OWASP API: {', '.join(f['owasp_api_2023']) or 'N/A'}",
              f"CWE: {f['cwe'] or 'no determinado'}", "Problema potencial:", f"  {f['descripcion']}",
              f"Confianza ({f.get('detector', 'modelo')}): {f['confianza']:.2f}", f"Severidad estimada: {f['severidad']}", f"Estado: {f['estado']}"]
    L += ["-" * 40, "REPORTES GENERADOS", "-" * 40] + list(files) + ["=" * 40]
    return "\n".join(L)

SEV_COLOR = {"Crítica": "#7f1d1d", "Alta": "#b91c1c", "Media": "#b45309", "Baja": "#15803d"}

def write_html(res, path):
    e = html.escape
    cats = res["por_categoria"]
    svc_rows = "".join(f"<tr><td>{e(s['name'])}</td><td>{e(', '.join(s['technologies'] + s['frameworks']))}</td><td>{s['archivos']}</td>"
                       f"<td><b>{s['hallazgos']}</b></td></tr>" for s in res["microservicios"])
    cat_rows = "".join(f"<tr><td>{e(c)}</td><td>{e(CATEGORIES[c])}</td><td><b>{n}</b></td></tr>"
                       for c, n in sorted(cats.items()))
    cards = ""
    for f in res["hallazgos"]:
        sev = f["severidad"]
        tags = "".join(f"<span class='tag'>{e(c)}</span>" for c in f["owasp_top10_2025"] + f["owasp_api_2023"]) or "<span class='tag'>sin categoría</span>"
        cards += f"""<div class="card" data-svc="{e(f['servicio'])}" data-cat="{e(' '.join(f['owasp_top10_2025'] + f['owasp_api_2023']))}">
<div class="hd"><b>{e(f['id'])}</b> · {e(f['descripcion'])} <span class="sev" style="background:{SEV_COLOR.get(sev,'#555')}">{e(sev)}</span></div>
<div class="meta">Servicio: <b>{e(f['servicio'])}</b> · Archivo: <code>{e(f['archivo'])}</code> · Línea {f['linea']} · CWE: {e(f['cwe'] or 'no determinado')}</div>
<div>{tags}</div>
<pre>{e(f['evidencia'])}</pre>
<div class="meta">Confianza ({e(f.get('detector', 'modelo'))}): <b>{f['confianza']:.2f}</b> · Estado: <b>{e(f['estado'])}</b> · Tipo: {e(f['tipo_hallazgo'])}</div>
<div class="meta"><b>Severidad:</b> {e(f['severidad_justificacion'])}</div>
<div class="rec"><b>Recomendación:</b> {e(f['recomendacion'])}</div></div>"""
    opts = "".join(f"<option>{e(s['name'])}</option>" for s in res["microservicios"])
    cov = ", ".join(res["cobertura"]["evaluadas"]); nev = ", ".join(res["cobertura"]["no_evaluadas"]) or "—"
    m = res["metricas_modelo"]
    origin = res.get("procedencia_modelo", {})
    provenance = "".join(
        f"<tr><th>{e(label)}</th><td><code>{e(str(origin.get(key, '')))}</code></td></tr>"
        for key, label in (("repository", "Repositorio"), ("revision", "Revisión de origen"),
                           ("release", "Versión de origen"), ("sha256", "SHA-256 verificado"),
                           ("scikit_learn", "scikit-learn requerido"))
    ) if origin else ""
    omission_rows = "".join(
        f"<tr><td>{e(item['archivo'])}</td><td>{e(item['motivo'])}</td></tr>"
        for item in res.get("archivos_omitidos", [])
    )
    doc = f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><title>VulnMiner · {e(res['proyecto'])}</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>
body{{font-family:system-ui,Segoe UI,Arial,sans-serif;margin:0;background:#f4f5f7;color:#1f2937}}
header{{background:#14532d;color:#fff;padding:20px 32px}} main{{padding:24px 32px;max-width:1100px;margin:auto}}
h2{{margin-top:32px}} table{{border-collapse:collapse;width:100%;background:#fff}} td,th{{border:1px solid #e5e7eb;padding:8px 10px;text-align:left;font-size:14px}}
th{{background:#f3f4f6}} .kpis{{display:flex;gap:16px;flex-wrap:wrap}} .kpi{{background:#fff;border-radius:8px;padding:14px 20px;box-shadow:0 1px 3px #0002}}
.kpi b{{font-size:26px;display:block}} .card{{background:#fff;border-radius:8px;padding:14px 18px;margin:12px 0;box-shadow:0 1px 3px #0002}}
.hd{{font-size:16px;margin-bottom:4px}} .meta{{font-size:13px;color:#4b5563;margin:4px 0}} pre{{background:#111827;color:#e5e7eb;padding:10px;border-radius:6px;overflow:auto;font-size:13px;white-space:pre-wrap}}
.tag{{display:inline-block;background:#dbeafe;color:#1e3a8a;border-radius:10px;padding:2px 9px;font-size:12px;margin-right:6px}}
.sev{{color:#fff;border-radius:10px;padding:2px 10px;font-size:12px;margin-left:8px}} .rec{{font-size:13px;background:#ecfdf5;padding:8px;border-radius:6px}}
.warn{{background:#fffbeb;border-left:4px solid #f59e0b;padding:10px 14px;font-size:14px}} select{{padding:6px}}
</style></head><body><header><h1 style="margin:0">VulnMiner · Reporte de seguridad</h1>
<div>Proyecto: <b>{e(res['proyecto'])}</b> · {e(res['fecha'])} · Estándares: {e(', '.join(res['estandares']))}</div></header><main>
<div class="kpis"><div class="kpi"><b>{len(res['microservicios'])}</b>microservicios</div><div class="kpi"><b>{res['archivos_analizados']}</b>archivos analizados</div>
<div class="kpi"><b>{len(res['hallazgos'])}</b>hallazgos potenciales</div><div class="kpi"><b>{res['umbral']}</b>umbral del modelo</div></div>
<p class="warn">{e(res['aviso'])}</p>
<h2>Por microservicio</h2><table><tr><th>Servicio</th><th>Tecnologías</th><th>Archivos</th><th>Hallazgos</th></tr>{svc_rows}</table>
<h2>Por categoría OWASP</h2><table><tr><th>Código</th><th>Categoría</th><th>Hallazgos</th></tr>{cat_rows or '<tr><td colspan=3>Sin hallazgos</td></tr>'}</table>
<h2>Hallazgos</h2><p>Filtrar por servicio: <select id="f" onchange="flt()"><option value="">(todos)</option>{opts}</select></p><div id="list">{cards or '<p>Sin hallazgos.</p>'}</div>
<h2>Identidad del modelo</h2><table>{provenance or '<tr><td>Sin procedencia registrada.</td></tr>'}</table>
<h2>Archivos omitidos</h2><p>Omisiones registradas en las rutas recorridas por el escáner; no constituye un inventario completo del repositorio.</p>
<table><tr><th>Archivo</th><th>Motivo</th></tr>{omission_rows or '<tr><td colspan=2>Sin omisiones registradas.</td></tr>'}</table>
<h2>Cobertura y limitaciones</h2><p><b>Categorías evaluadas por el modelo:</b> {e(cov)}</p><p><b>No evaluadas (sin datos/mecanismos suficientes):</b> {e(nev)}</p>
<p>Modelo: {e(res['modelo'])} · entrenado {e(res['entrenado'])} · F1 macro (test): {m['f1_macro']:.3f} · F1 micro: {m['f1_micro']:.3f}.
Estas métricas históricas provienen del artefacto original y no acreditan independencia por plantilla:
la auditoría del dataset identificó plantillas compartidas entre entrenamiento y prueba.
La evaluación exploratoria agrupada se documenta por separado y corresponde a otro modelo;
el desempeño en proyectos externos aún requiere validación.</p></main>
<script>function flt(){{var v=document.getElementById('f').value;document.querySelectorAll('.card').forEach(function(c){{c.style.display=(!v||c.dataset.svc===v)?'':'none'}})}}</script></body></html>"""
    Path(path).write_text(doc, encoding="utf-8")
