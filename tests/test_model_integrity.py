import hashlib
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from vulnminer import model
from vulnminer.model_identity import MODEL_SHA256, MODEL_SKLEARN_VERSION


class ModelIntegrityTests(unittest.TestCase):
    def test_bundled_artifact_matches_pinned_identity(self):
        data = model.verified_model_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), MODEL_SHA256)

    def test_replacing_artifact_and_checksum_cannot_change_trust(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "model.joblib"
            path.write_bytes(b"replacement pickle")
            path.with_suffix(".joblib.sha256").write_text(hashlib.sha256(path.read_bytes()).hexdigest())
            with patch.object(model, "ROOT", root), patch.object(model, "MODEL_PATH", path), patch.object(model.joblib, "load") as load:
                with self.assertRaises(ValueError):
                    model.load_bundle()
                load.assert_not_called()

    def test_checksum_tampering_rejected_before_deserialization(self):
        data = model.verified_model_bytes()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "model.joblib"
            path.write_bytes(data)
            path.with_suffix(".joblib.sha256").write_text("0" * 64)
            with patch.object(model, "ROOT", root), patch.object(model, "MODEL_PATH", path), patch.object(model.joblib, "load") as load:
                with self.assertRaises(ValueError):
                    model.load_bundle()
                load.assert_not_called()

    def test_deserializes_verified_buffer_and_attaches_provenance(self):
        data = model.verified_model_bytes()
        bundle = {key: None for key in ("vectorizer", "clf", "type_clf", "threshold", "model_name", "evaluated", "not_evaluated")}
        def deserialize(source):
            self.assertIsInstance(source, BytesIO)
            self.assertEqual(source.read(), data)
            return bundle
        with patch.object(model.sklearn, "__version__", MODEL_SKLEARN_VERSION), patch.object(model.joblib, "load", side_effect=deserialize):
            loaded = model.load_bundle()
        self.assertEqual(loaded["provenance"]["sha256"], MODEL_SHA256)
        self.assertEqual(loaded["provenance"]["release"], "v1.0.1")

    def test_wrong_runtime_never_deserializes(self):
        with patch.object(model.sklearn, "__version__", "0.0"), patch.object(model.joblib, "load") as load:
            with self.assertRaises(ValueError):
                model.load_bundle()
            load.assert_not_called()


if __name__ == "__main__":
    unittest.main()
