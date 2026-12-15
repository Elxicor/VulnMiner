import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from vulnminer.policy import DEFAULT, decide
from vulnminer.scanner import MAX_BYTES, Scanner
from vulnminer.report import write_html


class ScanOmissionsTests(unittest.TestCase):
    def scan(self, root, include_tests=False):
        scanner = Scanner.__new__(Scanner)
        scanner.b = {"model_name": "test", "trained_at": "test", "evaluated": [],
                     "not_evaluated": [], "summary_test": {}}
        scanner.thr = 0.5
        scanner.standards = set()
        scanner._proba = lambda texts: (np.zeros((len(texts), 1)), None)
        service = {"name": "app", "path": str(root), "rel": ".", "technologies": [], "frameworks": []}
        with patch("vulnminer.scanner.discover_services", return_value=[service]):
            return scanner.scan(root, include_tests=include_tests)

    def test_records_reasons_and_counts_root_file_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
            (root / "large.py").write_bytes(b"x" * (MAX_BYTES + 1))
            (root / "README.md").write_text("example", encoding="utf-8")
            (root / "empty.py").write_bytes(b"")
            (root / "test_app.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")
            result = self.scan(root)
            reasons = {item["archivo"]: item["motivo"] for item in result["archivos_omitidos"]}
            self.assertEqual(reasons, {"large.py": "tamano_excedido", "README.md": "formato_no_soportado",
                                      "empty.py": "sin_unidades_evaluables", "test_app.py": "pruebas_excluidas"})
            self.assertEqual(result["archivos_analizados"], 2)
            self.assertEqual(result["archivos_evaluados"], ["app.py"])

    def test_invalid_utf8_fails_policy_even_with_safe_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "safe.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
            (root / "broken.py").write_bytes(b"\xff\xfeinvalid")
            result = self.scan(root)
            self.assertEqual(result["errores_lectura"], ["broken.py"])
            self.assertIn({"archivo": "broken.py", "motivo": "codificacion_invalida"}, result["archivos_omitidos"])
            self.assertEqual(decide(result, DEFAULT), ("ERROR", 2))

    def test_include_tests_and_utf8_bom(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "test_app.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8-sig")
            result = self.scan(root, include_tests=True)
            self.assertEqual(result["archivos_evaluados"], ["test_app.py"])
            self.assertEqual(result["archivos_omitidos"], [])

    def test_html_includes_escaped_omissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
            result = self.scan(root)
            result["metricas_modelo"] = {"f1_macro": 0, "f1_micro": 0}
            result["archivos_omitidos"] = [{"archivo": "<example>.md", "motivo": "formato_no_soportado"}]
            output = root / "report.html"
            write_html(result, output)
            html = output.read_text(encoding="utf-8")
            self.assertIn("&lt;example&gt;.md", html)
            self.assertIn("formato_no_soportado", html)


if __name__ == "__main__":
    unittest.main()
