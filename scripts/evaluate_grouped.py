"""Evaluación binaria exploratoria con familias de plantilla separadas."""
import json
from pathlib import Path
import sys
import time
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.metrics import precision_recall_fscore_support

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vulnminer.features import build_vectorizer

df = pd.read_csv(ROOT / "data/dataset.csv").fillna("")
groups = df.template_id.astype(str)
outer = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
dev_idx, test_idx = next(outer.split(df, groups=groups))
dev = df.iloc[dev_idx].reset_index(drop=True)
test = df.iloc[test_idx].reset_index(drop=True)
inner = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=43)
train_idx, val_idx = next(inner.split(dev, groups=dev.template_id.astype(str)))
train = dev.iloc[train_idx]; val = dev.iloc[val_idx]
vec = build_vectorizer()
Xtr = vec.fit_transform(train.code); Xval = vec.transform(val.code); Xte = vec.transform(test.code)
ytr = train.vulnerable.to_numpy(); yval = val.vulnerable.to_numpy(); yte = test.vulnerable.to_numpy()
rows = []
for name, estimator in [("LogisticRegression", LogisticRegression(max_iter=2000, class_weight="balanced")), ("LinearSVC", LinearSVC(class_weight="balanced"))]:
    t0 = time.perf_counter(); estimator.fit(Xtr, ytr)
    val_scores = estimator.predict_proba(Xval)[:, 1] if hasattr(estimator, "predict_proba") else estimator.decision_function(Xval)
    threshold_grid = np.quantile(val_scores, np.linspace(0.1, 0.9, 17))
    threshold = max(threshold_grid, key=lambda t: precision_recall_fscore_support(yval, val_scores >= t, average="binary", zero_division=0)[2])
    test_scores = estimator.predict_proba(Xte)[:, 1] if hasattr(estimator, "predict_proba") else estimator.decision_function(Xte)
    precision, recall, f1, _ = precision_recall_fscore_support(yte, test_scores >= threshold, average="binary", zero_division=0)
    rows.append({"candidate": name, "threshold_selected_on_validation": float(threshold), "test_precision": float(precision), "test_recall": float(recall), "test_f1": float(f1), "seconds": round(time.perf_counter()-t0, 2)})
result = {"method": "GroupShuffleSplit by template_id, random_state 42/43; binary vulnerability only", "sizes": {"train": len(train), "validation": len(val), "test": len(test)}, "template_overlap": len(set(train.template_id)&set(test.template_id)), "results": rows, "deployment": "Exploratory only; original multi-label model retained"}
out = ROOT / "docs" / "evaluacion_agrupada.json"
out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
print(out)
