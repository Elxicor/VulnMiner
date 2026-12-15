"""Ejecutar: python scripts/evaluate_grouped_multilabel.py"""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    import pandas as pd
    from vulnminer.grouped_evaluation import evaluate
    source = ROOT / "data" / "dataset.csv"
    result = evaluate(pd.read_csv(source).fillna(""))
    result["dataset_sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
    output = ROOT / "docs" / "evaluacion_agrupada_multietiqueta.json"
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    print(json.dumps(result["test_summary"], indent=2))
    print(output)


if __name__ == "__main__":
    main()
