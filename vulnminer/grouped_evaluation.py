"""Evaluación multietiqueta exploratoria sin compartir plantillas entre particiones."""
import platform

import numpy as np
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_fscore_support
from sklearn.model_selection import GroupShuffleSplit
from sklearn.multiclass import OneVsRestClassifier

from .features import build_vectorizer
from .model import build_targets
from .taxonomy import TARGETS


def split_templates(df):
    if df.template_id.isna().any() or df.template_id.astype(str).str.strip().eq("").any():
        raise ValueError("Cada registro necesita un template_id válido")
    groups = df.template_id.astype(str)
    dev, test = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=42).split(df, groups=groups))
    train, val = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=43).split(
        df.iloc[dev], groups=groups.iloc[dev]))
    return [df.iloc[idx].reset_index(drop=True) for idx in (dev[train], dev[val], test)]


def select_threshold(y_validation, scores, eligible):
    if not eligible:
        raise ValueError("Sin etiquetas con soporte en entrenamiento y validación")
    def score(threshold):
        return precision_recall_fscore_support(
            y_validation[:, eligible], scores[:, eligible] >= threshold,
            average="macro", zero_division=0)[2]
    return float(max(np.linspace(.2, .8, 13), key=score))


def evaluate(df):
    train, val, test = split_templates(df)
    frames = {"train": train, "validation": val, "test": test}
    groups = {name: set(frame.template_id.astype(str)) for name, frame in frames.items()}
    overlaps = {f"{a}/{b}": len(groups[a] & groups[b])
                for a, b in (("train", "validation"), ("train", "test"), ("validation", "test"))}
    if any(overlaps.values()):
        raise ValueError("Plantillas compartidas entre particiones")
    vec = build_vectorizer()
    x_train = vec.fit_transform(train.code)
    x_val, x_test = vec.transform(val.code), vec.transform(test.code)
    y_train, y_val, y_test = (build_targets(frame) for frame in (train, val, test))
    model = OneVsRestClassifier(LogisticRegression(
        C=1, class_weight="balanced", max_iter=3000, random_state=42))
    model.fit(x_train, y_train)
    eligible = [j for j in range(1, len(TARGETS)) if y_train[:, j].sum() and y_val[:, j].sum()]
    threshold = select_threshold(y_val, model.predict_proba(x_val), eligible)
    predicted = model.predict_proba(x_test) >= threshold
    precision, recall, f1, support = precision_recall_fscore_support(y_test, predicted, zero_division=0)
    rows = []
    for j, label in enumerate(TARGETS):
        rows.append({"label": label, "precision": float(precision[j]), "recall": float(recall[j]),
                     "f1": float(f1[j]), "train_support": int(y_train[:, j].sum()),
                     "validation_support": int(y_val[:, j].sum()), "test_support": int(support[j]),
                     "unseen_in_training": bool(y_train[:, j].sum() == 0),
                     "no_test_support": bool(support[j] == 0)})
    micro = precision_recall_fscore_support(y_test[:, 1:], predicted[:, 1:], average="micro", zero_division=0)
    return {"method": "GroupShuffleSplit template_id; seeds 42/43; TF-IDF fitted only on train",
            "candidate": "OneVsRest LogisticRegression C=1 balanced; fixed before test",
            "versions": {"python": platform.python_version(), "scikit_learn": sklearn.__version__},
            "sizes": {name: len(frame) for name, frame in frames.items()}, "template_overlap": overlaps,
            "partition_ids": {name: frame.id.astype(str).tolist() for name, frame in frames.items()},
            "threshold": threshold, "threshold_labels": [TARGETS[j] for j in eligible],
            "threshold_selection": "validation macro F1; labels with train/validation support only",
            "test_summary": {"f1_vulnerability": float(f1[0]), "category_f1_macro_all": float(np.mean(f1[1:])),
                             "category_precision_micro": float(micro[0]), "category_recall_micro": float(micro[1]),
                             "category_f1_micro": float(micro[2])},
            "per_label": rows,
            "limitations": ["Agrupación por plantilla, no por proyecto externo independiente",
                            "Métricas por fragmento; no evalúan descubrimiento, localización ni política del escáner",
                            "Modelo exploratorio distinto del artefacto desplegado; no reemplaza sus métricas",
                            "Sin soporte de prueba no se puede acreditar detección de la categoría"],
            "deployment": "Original bundled model retained"}
