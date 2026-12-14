"""Auditoría reproducible del artefacto original; no reentrena ni modifica datos."""
import json
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_fscore_support
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from vulnminer.model import load_bundle
df = pd.read_csv(root / "data/dataset.csv").fillna("")
b = load_bundle()
train = df[df.split == "train"]
test = df[df.split == "test"]
overlap = len(set(train.template_id) & set(test.template_id))
X = b["vectorizer"].transform(test.code)
pred = (np.asarray(b["clf"].predict_proba(X))[:, 0] >= b["threshold"]).astype(int)
rows = {}
for source, part in test.groupby("source"):
    y = part.vulnerable.to_numpy(dtype=int)
    p = pred[test.index.get_indexer(part.index)]
    precision, recall, f1, _ = precision_recall_fscore_support(y, p, average="binary", zero_division=0)
    rows[source] = {"n": len(part), "precision": float(precision), "recall": float(recall), "f1": float(f1)}
report = {"n": len(df), "classes": df.vulnerable.value_counts().to_dict(), "sources": df.source.value_counts().to_dict(), "languages": df.language.value_counts().to_dict(), "exact_code_duplicates": int(df.code.duplicated().sum()), "train_test_template_overlap": overlap, "test_by_source": rows, "caveat": "El test original comparte familias de plantillas con entrenamiento; estas métricas no prueban generalización a código real."}
out = root / "docs" / "auditoria_modelo.json"
out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
print(out)
