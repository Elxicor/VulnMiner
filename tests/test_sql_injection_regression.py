import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from vulnminer.policy import DEFAULT, decide
from vulnminer.scanner import Scanner
from vulnminer.sql_checks import python_sql_findings

PR33 = '''# PRUEBA INTENCIONALMENTE INSEGURA. NO FUSIONAR.
# Muestra aislada para probar deteccion de inyeccion SQL.
def find_user(cursor, username):
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    return cursor.execute(query)
'''


class SqlInjectionRegressionTests(unittest.TestCase):
    def findings(self, text):
        return python_sql_findings(text, "products", "app.py", {"owasp2025"})

    def test_exact_pr33_is_detected_at_execute(self):
        results = self.findings(PR33)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["cwe"], "CWE-89")
        self.assertEqual(results[0]["linea"], 5)
        self.assertEqual(results[0]["owasp_top10_2025"], ["A05:2025"])

    def test_safe_queries_are_not_flagged(self):
        for text in [
            'cursor.execute("SELECT * FROM users WHERE username = ?", (username,))',
            'cursor.execute("SELECT * FROM users WHERE username = %s", (username,))',
            'cursor.execute("SELECT * FROM users WHERE username = :name", {"name": username})',
            'query = "SELECT * FROM users WHERE id = " + "1"\ncursor.execute(query)',
            '# cursor.execute("SELECT * FROM users WHERE id = " + user_input)',
        ]:
            with self.subTest(text=text):
                self.assertEqual(self.findings(text), [])

    def test_fstrings_format_and_percent_interpolation(self):
        for expression in [
            'f"SELECT * FROM users WHERE name = {username}"',
            '"SELECT * FROM users WHERE name = {}".format(username)',
            '"SELECT * FROM users WHERE name = %s" % username',
        ]:
            with self.subTest(expression=expression):
                self.assertEqual(len(self.findings(f"cursor.execute({expression})")), 1)

    def test_reassignment_to_parameterized_query_clears_dynamic_value(self):
        source = 'q = "SELECT * FROM users WHERE id = " + user_id\nq = "SELECT * FROM users WHERE id = ?"\ncursor.execute(q, (user_id,))'
        self.assertEqual(self.findings(source), [])

    def test_scan_blocks_exact_pr33_even_when_model_predicts_safe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "vulnminer_test_injection.py").write_text(PR33, encoding="utf-8")
            scanner = Scanner.__new__(Scanner)
            scanner.b = {"model_name": "mock-safe", "trained_at": "test", "evaluated": [], "not_evaluated": [], "summary_test": {}}
            scanner.thr = .5
            scanner.standards = {"owasp2025"}
            scanner._proba = lambda texts: (np.zeros((len(texts), 1)), None)
            result = scanner.scan(root)
            self.assertEqual(decide(result, DEFAULT), ("BLOCKED", 1))
            self.assertEqual(result["hallazgos_bloqueantes"], 1)
            self.assertTrue(result["hallazgos"][0]["bloqueante"])


if __name__ == "__main__":
    unittest.main()
