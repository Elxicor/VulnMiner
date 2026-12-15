import unittest

import numpy as np
import pandas as pd

from vulnminer.grouped_evaluation import select_threshold, split_templates


class GroupedEvaluationTests(unittest.TestCase):
    def test_all_pairs_disjoint_and_every_row_preserved(self):
        data = pd.DataFrame({"id": range(120), "template_id": [f"group-{i // 3}" for i in range(120)]})
        partitions = split_templates(data)
        groups = [set(frame.template_id) for frame in partitions]
        for i, left in enumerate(groups):
            for right in groups[i + 1:]:
                self.assertFalse(left & right)
        self.assertEqual(sorted(row for frame in partitions for row in frame.id), list(range(120)))
        again = split_templates(data)
        self.assertEqual([frame.id.tolist() for frame in partitions], [frame.id.tolist() for frame in again])

    def test_missing_template_id_rejected(self):
        for missing in ("", " ", None):
            with self.assertRaises(ValueError):
                split_templates(pd.DataFrame({"template_id": [missing]}))

    def test_threshold_uses_only_eligible_validation_columns(self):
        y = np.array([[0, 0], [0, 1]])
        scores = np.array([[.9, .3], [.1, .7]])
        threshold = select_threshold(y, scores, [1])
        self.assertTrue(np.array_equal(scores[:, 1] >= threshold, y[:, 1]))
        changed = scores.copy()
        changed[:, 0] = 1 - changed[:, 0]
        self.assertEqual(threshold, select_threshold(y, changed, [1]))
        with self.assertRaises(ValueError):
            select_threshold(y, scores, [])


if __name__ == "__main__":
    unittest.main()
