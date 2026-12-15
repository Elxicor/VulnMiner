import unittest

from vulnminer.coverage import differential_coverage
from vulnminer.policy import DEFAULT, decide


class DifferentialCoverageTests(unittest.TestCase):
    def make_report(self, changed, evaluated, compatible):
        return {
            "diff": {"changed": changed},
            "archivos_analizados": 100,
            "microservicios": [{"unidades": 100}],
            "hallazgos": [],
            **differential_coverage(changed, evaluated, compatible),
        }

    def test_old_files_cannot_cover_missing_changed_code(self):
        report = self.make_report(["new.py"], ["old.py"], ["new.py"])
        self.assertEqual(report["archivos_modificados_evaluados"], [])
        self.assertEqual(report["archivos_modificados_no_evaluados"], ["new.py"])
        self.assertEqual(decide(report, DEFAULT), ("ERROR", 2))

    def test_partial_changed_coverage_fails(self):
        report = self.make_report(["a.py", "b.py"], ["a.py"], ["a.py", "b.py"])
        self.assertEqual(decide(report, DEFAULT), ("ERROR", 2))

    def test_all_changed_code_evaluated_passes(self):
        report = self.make_report(["a.py", "README.md"], ["a.py", "old.py"], ["a.py"])
        self.assertEqual(report["archivos_modificados_evaluados"], ["a.py"])
        self.assertEqual(report["archivos_modificados_no_compatibles"], ["README.md"])
        self.assertEqual(decide(report, DEFAULT), ("PASS", 0))

    def test_minimum_applies_to_changed_code(self):
        report = self.make_report(["a.py"], ["a.py", "old.py"], ["a.py"])
        self.assertEqual(decide(report, {**DEFAULT, "minimum_coverage": 2}), ("ERROR", 2))

    def test_documentation_only_is_not_claimed_as_evaluated(self):
        report = self.make_report(["README.md"], ["old.py"], [])
        self.assertEqual(report["archivos_modificados_evaluados"], [])
        self.assertEqual(decide(report, DEFAULT), ("PASS", 0))

    def test_diff_without_coverage_metadata_fails(self):
        report = self.make_report([], [], [])
        del report["archivos_modificados_evaluados"]
        self.assertEqual(decide(report, DEFAULT), ("ERROR", 2))


if __name__ == "__main__":
    unittest.main()
