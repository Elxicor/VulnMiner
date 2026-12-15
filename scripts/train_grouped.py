"""Entrena un candidato reproducible y conserva el modelo aprobado."""
import hashlib
import json
import platform
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    import pandas as pd
    import sklearn
    from threadpoolctl import threadpool_limits
    from vulnminer.training import train
    source = ROOT / "data" / "dataset.csv"
    target = ROOT / "tmp" / "trained_candidate.joblib"
    with threadpool_limits(limits=1):
        result = train(pd.read_csv(source).fillna(""), save=True, output_path=target)
    bundle = result["bundle"]
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    target.with_suffix(".joblib.sha256").write_text(digest + "\n", encoding="ascii")
    summary = {"model_name": bundle["model_name"], "threshold": bundle["threshold"],
               "label_thresholds": bundle["label_thresholds"],
               "summary_test": bundle["summary_test"],
               "category_f1_macro_all": sum(row["f1"] for row in bundle["metrics_test"][1:]) / (len(bundle["metrics_test"]) - 1),
               "per_label": bundle["metrics_test"], "evaluated": bundle["evaluated"],
               "not_evaluated": bundle["not_evaluated"], "protocol": bundle["training_protocol"],
               "validation_candidates": result["results"].to_dict("records"),
               "dataset_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
               "candidate_sha256": digest, "candidate_path": "tmp/trained_candidate.joblib",
               "python": platform.python_version(), "scikit_learn": sklearn.__version__}
    output = ROOT / "docs" / "entrenamiento_agrupado.json"
    output.write_text(json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    print(json.dumps(bundle["summary_test"], indent=2), flush=True)
    print(output, flush=True)


if __name__ == "__main__":
    main()
