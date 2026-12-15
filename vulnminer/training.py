"""Entrenamiento reproducible de punta a punta (misma lógica que los notebooks 03 y 04)."""
import time, datetime
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit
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
    fit_idx, calibration_idx = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=44).split(tr, groups=tr.template_id))
    calibration = tr.iloc[calibration_idx].reset_index(drop=True)
    tr = tr.iloc[fit_idx].reset_index(drop=True)
    for frame in (tr, va, te):
        if set(frame.template_id) & set(calibration.template_id) or set(frame.code) & set(calibration.code):
            raise ValueError("Contaminación del conjunto de calibración")
    vec = build_vectorizer()
    Xtr = vec.fit_transform(tr.code); Xva = vec.transform(va.code); Xte = vec.transform(te.code)
    Xcal = vec.transform(calibration.code)
    Ytr, Yva, Yte = build_targets(tr), build_targets(va), build_targets(te)
    Ycal = build_targets(calibration)
    ev = evaluated_labels(Ytr, Yva)
    if not ev:
        raise ValueError("Sin categorías con soporte suficiente para seleccionar el modelo")
    ev_idx = [0] + [TARGETS.index(l) for l in ev]
    rows, models, model_thresholds = [], {}, {}
    for name, params, factory in candidates():
        t0 = time.time()
        m = fit_model(factory, Xtr, Ytr, Xcal, Ycal)
        P = proba(m, Xva)
        thresholds = tune_thresholds(Yva, P, ev_idx)
        gated = gate_probabilities(P, thresholds)
        tab, s = metrics_table(Yva[:, ev_idx], gated[:, ev_idx], .5, [TARGETS[i] for i in ev_idx])
        key = f"{name} {params}"
        models[key] = m
        model_thresholds[key] = thresholds
        rows.append(dict(algoritmo=name, hiperparametros=str(params), threshold=float(thresholds[0]),
                         selection_score=(s["f1_macro"] + s["f1_vuln"]) / 2,
                         f1_macro_val=s["f1_macro"], f1_micro_val=s["f1_micro"],
                         f1_vuln_val=s["f1_vuln"], seg=round(time.time() - t0, 1), _key=key))
        if verbose:
            print(f"{key:55s} F1-macro val={s['f1_macro']:.3f} F1-micro={s['f1_micro']:.3f}  ({rows[-1]['seg']}s)")
    res = pd.DataFrame(rows).sort_values("selection_score", ascending=False, kind="stable").reset_index(drop=True)
    best_key = res.loc[0, "_key"]; best = models[best_key]
    thresholds = model_thresholds[best_key]
    thr = float(res.loc[0, "threshold"])
    # cabeza auxiliar: tipo de vulnerabilidad (→ CWE, descripción, remediación)
    type_clf = LogisticRegression(C=30, max_iter=3000, class_weight="balanced", random_state=42).fit(Xtr, tr.vuln_type)
    Pte = proba(best, Xte)
    tab_te, s_te = metrics_table(Yte, gate_probabilities(Pte, thresholds), .5)
    bundle = dict(vectorizer=vec, clf=best, type_clf=type_clf, targets=TARGETS, threshold=thr, evaluated=ev,
                  not_evaluated=[l for l in LABELS if l not in ev], model_name=best_key,
                  label_thresholds={label: float(thresholds[j]) for j, label in enumerate(TARGETS) if j > 0},
                  metrics_test=tab_te.to_dict("records"), summary_test=s_te,
                  trained_at=datetime.datetime.now().isoformat(timespec="seconds"),
                  n_train=len(tr), n_calibration=len(calibration), n_val=len(va), n_test=len(te),
                  training_protocol={"split": "GroupShuffleSplit template_id seeds 42/43",
                                     "selection": "validation only; binary threshold and supported per-label thresholds; binary gating",
                                     "calibration": "training-only grouped holdout seed 44; vectorizer fitted on fit partition only",
                                     "template_overlap": 0,
                                     "partition_ids": {name: frame.id.astype(str).tolist() for name, frame in (("train", tr), ("calibration", calibration), ("validation", va), ("test", te))}})
    if save:
        save_bundle(bundle, output_path)
    return dict(bundle=bundle, results=res, models=models, X=(Xtr, Xva, Xte), Y=(Ytr, Yva, Yte), frames=(tr, va, te))


def gate_probabilities(probabilities, thresholds):
    prediction = probabilities >= thresholds
    prediction[:, 1:] &= prediction[:, :1]
    return prediction.astype(float)


def tune_thresholds(y_validation, probabilities, eligible):
    from sklearn.metrics import f1_score
    grid = np.linspace(.1, .9, 17)
    thresholds = np.full(y_validation.shape[1], 1.1)
    thresholds[0] = max(grid, key=lambda t: f1_score(y_validation[:, 0], probabilities[:, 0] >= t, zero_division=0))
    gate = probabilities[:, 0] >= thresholds[0]
    for j in eligible:
        if j == 0:
            continue
        # Evitar ajustar umbrales individuales con muestras escasas.
        positives = int(y_validation[:, j].sum())
        if positives >= 5 and len(y_validation) - positives >= 5:
            thresholds[j] = max(grid, key=lambda t: f1_score(y_validation[:, j], (probabilities[:, j] >= t) & gate, zero_division=0))
        else:
            thresholds[j] = .5
    return thresholds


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
