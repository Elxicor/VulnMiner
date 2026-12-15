"""Evaluación funcional de la herramienta sobre un proyecto con verdad de terreno (fase Assess)."""
import json
from pathlib import Path
import pandas as pd
from .paths import safe_path

def evaluate_project(report, ground_truth_path, project_root):
    gt = json.loads(Path(ground_truth_path).read_text(encoding="utf-8"))
    root = Path(project_root)
    rows, covered = [], set()
    for g in gt:
        source = root / g["archivo"]
        if not safe_path(source, root):
            raise ValueError("La referencia de evaluación apunta a un enlace o fuera del proyecto")
        lines = source.read_text(encoding="utf-8", errors="ignore").splitlines()
        ln = next((i + 1 for i, l in enumerate(lines) if g["needle"] in l), None)
        hits = [f for f in report["hallazgos"] if f["archivo"] == g["archivo"] and ln and f["rango"][0] <= ln <= f["rango"][1]]
        pred = {c for f in hits for c in f["owasp_top10_2025"] + f["owasp_api_2023"]}
        for f in hits:
            covered.add(f["id"])
        exp = set(g["labels"])
        rows.append(dict(archivo=g["archivo"], linea_esperada=ln, esperado="|".join(sorted(exp)),
                         detectado=bool(hits), predicho="|".join(sorted(pred)),
                         categorias_ok=bool(exp & pred), categorias_exactas=exp == pred))
    df = pd.DataFrame(rows)
    fps = [f for f in report["hallazgos"] if f["id"] not in covered]
    n_find = len(report["hallazgos"])
    summ = dict(vulnerabilidades_sembradas=len(df), detectadas=int(df.detectado.sum()),
                recall_deteccion=round(df.detectado.mean(), 3),
                recall_categoria=round(df.categorias_ok.mean(), 3),
                hallazgos_totales=n_find, hallazgos_sin_vulnerabilidad_sembrada=len(fps),
                precision_hallazgos=round((n_find - len(fps)) / n_find, 3) if n_find else 0.0)
    return df, summ, fps
