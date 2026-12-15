"""Entrenamiento reproducible de punta a punta (misma lógica que los notebooks 03 y 04)."""
import time, datetime
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from .features import build_vectorizer
from .model import (build_targets, candidates, fit_model, proba, metrics_table, save_bundle)
from .taxonomy import TARGETS, LABELS
from .grouped_evaluation import split_templates
from .model import MODEL_PATH

def evaluated_labels(Ytr, Yval, min_train=10, min_val=3):
    return [l for j, l in enumerate(TARGETS) if j > 0 and Ytr[:, j].sum() >= min_train and Yval[:, j].sum() >= min_val]

def train(df, verbose=True, save=False, output_path=None):
    if save and (output_path is None or Path(output_path).resolve() == MODEL_PATH.resolve()):
        raise ValueError("Indique una ruta de candidato distinta del modelo aprobado")
    tr, va, te = split_templates(df)
    for left, right in ((tr, va), (tr, te), (va, te)):
        if set(left.template_id) & set(right.template_id) or set(left.code) & set(right.code):
            raise ValueError("Contaminación entre particiones por plantilla o código duplicado")
    vec = build_vectorizer()
    Xtr = vec.fit_transform(tr.code); Xva = vec.transform(va.code); Xte = vec.transform(te.code)
    Ytr, Yva, Yte = build_targets(tr), build_targets(va), build_targets(te)
    ev = evaluated_labels(Ytr, Yva)
    if not ev:
        raise ValueError("Sin categorías con soporte suficiente para seleccionar el modelo")
    ev_idx = [0] + [TARGETS.index(l) for l in ev]
    rows, models = [], {}
    for name, params, factory in candidates():
        t0 = time.time()
        m = fit_model(factory, Xtr, Ytr, Xva, Yva)
        P = proba(m, Xva)
        thr = select_training_threshold(Yva[:, ev_idx], P[:, ev_idx])
        tab, s = metrics_table(Yva[:, ev_idx], P[:, ev_idx], thr, [TARGETS[i] for i in ev_idx])
        key = f"{name} {params}"
        models[key] = m
        rows.append(dict(algoritmo=name, hiperparametros=str(params), threshold=thr,
                         selection_score=(s["f1_macro"] + s["f1_vuln"]) / 2,
                         f1_macro_val=s["f1_macro"], f1_micro_val=s["f1_micro"],
                         f1_vuln_val=s["f1_vuln"], seg=round(time.time() - t0, 1), _key=key))
        if verbose:
            print(f"{key:55s} F1-macro val={s['f1_macro']:.3f} F1-micro={s['f1_micro']:.3f}  ({rows[-1]['seg']}s)")
    res = pd.DataFrame(rows).sort_values("selection_score", ascending=False, kind="stable").reset_index(drop=True)
    best_key = res.loc[0, "_key"]; best = models[best_key]
    thr = float(res.loc[0, "threshold"])
    # cabeza auxiliar: tipo de vulnerabilidad (→ CWE, descripción, remediación)
    type_clf = LogisticRegression(C=30, max_iter=3000, class_weight="balanced", random_state=42).fit(Xtr, tr.vuln_type)
    Pte = proba(best, Xte)
    tab_te, s_te = metrics_table(Yte, Pte, thr)
    bundle = dict(vectorizer=vec, clf=best, type_clf=type_clf, targets=TARGETS, threshold=thr, evaluated=ev,
                  not_evaluated=[l for l in LABELS if l not in ev], model_name=best_key,
                  metrics_test=tab_te.to_dict("records"), summary_test=s_te,
                  trained_at=datetime.datetime.now().isoformat(timespec="seconds"),
                  n_train=len(tr), n_val=len(va), n_test=len(te),
                  training_protocol={"split": "GroupShuffleSplit template_id seeds 42/43",
                                     "selection": "validation only: mean of binary and eligible category macro F1",
                                     "template_overlap": 0,
                                     "partition_ids": {name: frame.id.astype(str).tolist() for name, frame in (("train", tr), ("validation", va), ("test", te))}})
    if save:
        save_bundle(bundle, output_path)
    return dict(bundle=bundle, results=res, models=models, X=(Xtr, Xva, Xte), Y=(Ytr, Yva, Yte), frames=(tr, va, te))


def select_training_threshold(Y, P):
    from sklearn.metrics import f1_score
    def objective(t):
        prediction = P >= t
        return (f1_score(Y[:, 0], prediction[:, 0], zero_division=0) +
                f1_score(Y[:, 1:], prediction[:, 1:], average="macro", zero_division=0)) / 2
    return float(max(np.linspace(.2, .8, 13), key=objective))

if __name__ == "__main__":
    from .dataset import ROOT
    d = pd.read_csv(ROOT / "data" / "dataset.csv").fillna("")
    out = train(d)
    b = out["bundle"]
    print("\nMejor modelo:", b["model_name"], "| umbral:", b["threshold"])
    print("Test:", {k: round(v, 3) for k, v in b["summary_test"].items()})
    print("Evaluadas:", b["evaluated"]); print("No evaluadas:", b["not_evaluated"])
