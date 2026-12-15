import unittest

import numpy as np
from scipy import sparse

from vulnminer.model import RFProba
from vulnminer.training import evaluated_labels, select_training_threshold, train
from vulnminer.taxonomy import TARGETS


class TrainingProtocolTests(unittest.TestCase):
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
