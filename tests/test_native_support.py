import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from vulnminer.native_dataset import generate
from vulnminer.discovery import discover_services
from vulnminer.scanner import Scanner, classify, segment
from vulnminer.features import NativeFeatures


class NativeSupportTests(unittest.TestCase):
    def test_native_hash_features_transfer_between_functions(self):
        values = NativeFeatures().transform(["MD5(data, size, output);", "SHA1(data, size, output);", "SHA256(data, size, output);"]).toarray()
        np.testing.assert_array_equal(values[0], values[1])
        self.assertFalse(np.array_equal(values[0], values[2]))

    def test_extensions_and_segmentation(self):
        for language, extensions in (("c", (".c", ".h")), ("cpp", (".cpp", ".cc", ".cxx", ".hpp", ".hh", ".hxx"))):
            for extension in extensions:
                self.assertEqual(classify(Path("sample" + extension)), (language, "code"))
            self.assertTrue(segment("int run(const char *input) {\n    return system(input);\n}", language, "code"))

    def test_native_data_balanced_unique_and_grouped_by_family(self):
        rows = generate()
        self.assertEqual(len(rows), 432)
        self.assertEqual(len({row["id"] for row in rows}), 432)
        self.assertEqual(len({row["code"] for row in rows}), 432)
        self.assertEqual(rows, generate())
        for language in ("c", "cpp"):
            subset = [row for row in rows if row["language"] == language]
            self.assertEqual(len(subset), 216)
            self.assertEqual(sum(row["vulnerable"] for row in subset), 108)
        for group in {row["template_id"] for row in rows}:
            family = [row for row in rows if row["template_id"] == group]
            self.assertEqual({row["vulnerable"] for row in family}, {0, 1})
            self.assertEqual({row["language"] for row in family}, {"c", "cpp"})

    def test_discovery_and_scanning_native_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app.c").write_text("int main(void) {\n    return 0;\n}\n")
            (root / "app.cpp").write_text("int run() {\n    return 1;\n}\n")
            services = discover_services(root)
            self.assertEqual(set(services[0]["technologies"]), {"c", "cpp"})
            scanner = Scanner.__new__(Scanner)
            scanner.b = {"model_name": "test", "trained_at": "test", "evaluated": [], "not_evaluated": [], "summary_test": {}}
            scanner.thr = .5
            scanner.standards = set()
            scanner._proba = lambda texts: (np.zeros((len(texts), 1)), None)
            result = scanner.scan(root)
            self.assertEqual(result["archivos_evaluados"], ["app.c", "app.cpp"])
            self.assertEqual(result["archivos_omitidos"], [])


if __name__ == "__main__":
    unittest.main()
