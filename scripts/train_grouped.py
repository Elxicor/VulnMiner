"""Entrena un candidato reproducible y conserva el modelo aprobado."""
import hashlib
import argparse
from io import BytesIO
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
    from vulnminer.training import train, gate_probabilities
    from vulnminer.model import proba
    from vulnminer.taxonomy import TARGETS
    from sklearn.metrics import f1_score, precision_score, recall_score
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-model", type=Path, default=ROOT / "tmp" / "trained_candidate.joblib")
    parser.add_argument("--output-report", type=Path, default=ROOT / "docs" / "entrenamiento_agrupado.json")
    args = parser.parse_args()
    source = ROOT / "data" / "dataset.csv"
    source_bytes = source.read_bytes()
    target = args.output_model.resolve()
    with threadpool_limits(limits=1):
        result = train(pd.read_csv(BytesIO(source_bytes)).fillna(""), save=True, output_path=target)
    bundle = result["bundle"]
    thresholds = [bundle["threshold"]] + [bundle["label_thresholds"][label] for label in TARGETS[1:]]
    predicted = gate_probabilities(proba(bundle["clf"], result["X"][2]), thresholds)
    truth = result["Y"][2]
    test = result["frames"][2]
    by_language = {}
    for language in sorted(test.language.unique()):
        mask = test.language.to_numpy() == language
        by_language[language] = {"test_rows": int(mask.sum()),
                                "vulnerable_rows": int(truth[mask, 0].sum()),
                                "precision": float(precision_score(truth[mask, 0], predicted[mask, 0], zero_division=0)),
                                "recall": float(recall_score(truth[mask, 0], predicted[mask, 0], zero_division=0)),
                                "f1_binary": float(f1_score(truth[mask, 0], predicted[mask, 0], zero_division=0)),
                                "f1_categories_micro": float(f1_score(truth[mask, 1:], predicted[mask, 1:], average="micro", zero_division=0))}
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    target.with_suffix(".joblib.sha256").write_text(digest + "\n", encoding="ascii")
    summary = {"model_name": bundle["model_name"], "threshold": bundle["threshold"],
               "label_thresholds": bundle["label_thresholds"],
               "summary_test": bundle["summary_test"],
               "category_f1_macro_all": sum(row["f1"] for row in bundle["metrics_test"][1:]) / (len(bundle["metrics_test"]) - 1),
               "per_label": bundle["metrics_test"], "evaluated": bundle["evaluated"],
               "not_evaluated": bundle["not_evaluated"], "protocol": bundle["training_protocol"],
               "validation_candidates": result["results"].to_dict("records"),
               "dataset_sha256": hashlib.sha256(source_bytes).hexdigest(),
               "candidate_sha256": digest, "candidate_path": target.relative_to(ROOT).as_posix(),
               "by_language": by_language,
               "python": platform.python_version(), "scikit_learn": sklearn.__version__}
    output = args.output_report.resolve()
    output.write_text(json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    print(json.dumps(bundle["summary_test"], indent=2), flush=True)
    print(output, flush=True)


if __name__ == "__main__":
    main()
