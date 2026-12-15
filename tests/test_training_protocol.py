import unittest

import numpy as np
from scipy import sparse

from vulnminer.model import RFProba, SvmProba
from types import SimpleNamespace
from vulnminer.training import evaluated_labels, select_training_threshold, train, tune_thresholds, gate_probabilities
from vulnminer.taxonomy import TARGETS
from vulnminer.scanner import Scanner


class TrainingProtocolTests(unittest.TestCase):
    def test_scanner_uses_saved_category_threshold(self):
        scanner = Scanner.__new__(Scanner)
        scanner.b = {"evaluated": [TARGETS[1]], "label_thresholds": {TARGETS[1]: .3}}
        scanner.thr = .5
        scanner.type_names = ["safe"]
        scanner.standards = {"owasp2025"}
        scanner._locate = lambda text, score: 0
        probabilities = np.zeros(len(TARGETS))
        probabilities[0], probabilities[1] = .9, .4
        finding = scanner._finding("app", "app.py", "python", 1, 2, "a\nb", probabilities, np.array([1.]))
        self.assertEqual(finding["owasp_top10_2025"], [TARGETS[1]])
        scanner.label_thresholds = {}
        finding = scanner._finding("app", "app.py", "python", 1, 2, "a\nb", probabilities, np.array([1.]))
        self.assertEqual(finding["owasp_top10_2025"], [])

    def test_svm_sigmoid_is_finite_for_extreme_margins(self):
        estimator = SvmProba()
        estimator.a_, estimator.b_ = 1., 0.
        estimator.ovr_ = SimpleNamespace(decision_function=lambda x: np.array([[-1e300, 1e300]]))
        with np.errstate(over="raise"):
            np.testing.assert_array_equal(estimator.predict_proba(None), [[0., 1.]])

    def test_binary_gate_suppresses_categories_for_safe_prediction(self):
        probabilities = np.array([[.1, .99], [.9, .99]])
        predictions = gate_probabilities(probabilities, np.array([.5, .5]))
        np.testing.assert_array_equal(predictions, [[0, 0], [1, 1]])

    def test_unsupported_labels_disabled_and_low_support_not_tuned(self):
        y = np.zeros((12, 4), dtype=int)
        y[6:, 0] = 1
        y[6:, 1] = 1
        y[6:8, 2] = 1
        p = np.where(y, .8, .2)
        thresholds = tune_thresholds(y, p, [0, 1, 2])
        self.assertEqual(thresholds[2], .5)
        self.assertGreater(thresholds[3], 1)
        np.testing.assert_array_equal(gate_probabilities(p, thresholds), y)

    def test_label_selection_uses_validation_support(self):
        training = np.ones((12, len(TARGETS)), dtype=int)
        validation = np.zeros((4, len(TARGETS)), dtype=int)
        validation[:, 1] = 1
        self.assertEqual(evaluated_labels(training, validation), [TARGETS[1]])

    def test_threshold_accounts_for_binary_and_categories(self):
        y = np.array([[0, 0], [1, 1]])
        scores = np.array([[.25, .25], [.7, .7]])
        threshold = select_training_threshold(y, scores)
        np.testing.assert_array_equal(scores >= threshold, y)

    def test_training_cannot_overwrite_approved_artifact(self):
        with self.assertRaises(ValueError):
            train(None, save=True)

    def test_random_forest_constant_positive_label_is_one(self):
        x = sparse.csr_matrix([[0], [1], [2], [3]])
        y = np.array([[1, 0], [1, 1], [1, 0], [1, 1]])
        estimator = RFProba(n_estimators=5, random_state=42).fit(x, y)
        np.testing.assert_array_equal(estimator.predict_proba(x)[:, 0], np.ones(4))


if __name__ == "__main__":
    unittest.main()
