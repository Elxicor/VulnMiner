import json
from pathlib import Path
import subprocess
from vulnminer.branches import allowed
from vulnminer.cli import main
from vulnminer.gitdiff import changed_files
from vulnminer.model import load_bundle, MODEL_PATH

def test_branch_matrix():
    assert allowed("feature/a", "dev", "o/r", "o/r")
    assert allowed("dev", "test", "o/r", "o/r")
    assert allowed("test", "main", "o/r", "o/r")
    for source, target in [("feature/a", "test"), ("feature/a", "main"), ("dev", "main"), ("other", "dev")]:
        assert not allowed(source, target, "o/r", "o/r")
    assert not allowed("feature/a", "dev", "attacker/r", "o/r")

def test_error_keeps_report(tmp_path):
    project = tmp_path / "project"; project.mkdir()
    (project / "app.py").write_text("print('hello')\n")
    out = tmp_path / "out"
    assert main(["scan", str(project), "--model", "bad.joblib", "--output", str(out)]) == 2
    report = json.loads((out / "analisis.json").read_text())
    assert report["resultado"] == "ERROR" and report["codigo_salida"] == 2

def test_tampered_model_rejected(tmp_path):
    model = tmp_path / "model.joblib"; model.write_bytes(b"malicious pickle")
    assert model.exists()
    try:
        load_bundle(model)
    except ValueError:
        pass
    else:
        raise AssertionError("Se aceptó modelo externo")

def test_checksum_rejects_tampering(tmp_path, monkeypatch):
    import vulnminer.model as model_module
    path = tmp_path / "vulnminer_model.joblib"
    path.write_bytes(b"not a trusted model")
    (tmp_path / "vulnminer_model.joblib.sha256").write_text("0" * 64)
    monkeypatch.setattr(model_module, "MODEL_PATH", path)
    try:
        model_module.load_bundle()
    except ValueError as exc:
        assert "Integridad" in str(exc)
    else:
        raise AssertionError("Se aceptó artefacto modificado")

def test_empty_project_fails_closed(tmp_path):
    out = tmp_path / "out"
    assert main(["scan", str(tmp_path), "--output", str(out)]) == 2
    assert json.loads((out / "analisis.json").read_text())["resultado"] == "ERROR"

def test_invalid_config_fails_closed(tmp_path):
    (tmp_path / "app.py").write_text("def add(a, b):\n    return a + b\n")
    (tmp_path / ".vulnminer.yml").write_text("schema_version: 1\nanalyzers: []\n")
    out = tmp_path / "out"
    assert main(["scan", str(tmp_path), "--output", str(out)]) == 2
    assert json.loads((out / "analisis.json").read_text())["resultado"] == "ERROR"

def test_policy_downgrade_rejected(tmp_path, monkeypatch):
    from vulnminer.policy import load_config
    (tmp_path / ".vulnminer.yml").write_text("schema_version: 1\nprofile: generic\nblocking_severities: []\n")
    try:
        load_config(tmp_path)
    except ValueError:
        pass
    else:
        raise AssertionError("Se permitió desactivar todos los bloqueos")
    monkeypatch.setenv("VM_PROFILE", "espe")
    (tmp_path / ".vulnminer.yml").write_text("schema_version: 1\nprofile: generic\n")
    try:
        load_config(tmp_path)
    except ValueError:
        pass
    else:
        raise AssertionError("Se permitió bajar el perfil exigido por CI")

def test_safe_code_returns_zero(tmp_path):
    (tmp_path / "app.py").write_text("def add(a, b):\n    return a + b\n")
    out = tmp_path / "out"
    assert main(["scan", str(tmp_path), "--output", str(out)]) == 0
    assert json.loads((out / "analisis.json").read_text())["resultado"] == "PASS"

def test_gitdiff_handles_rename_and_delete(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(tmp_path), *args], stderr=subprocess.DEVNULL).decode().strip()
    git("init")
    git("config", "user.email", "test@example.invalid")
    git("config", "user.name", "Test")
    (tmp_path / "old.py").write_text("x = 1\n")
    (tmp_path / "gone.py").write_text("y = 1\n")
    git("add", "."); git("commit", "-m", "base")
    base = git("rev-parse", "HEAD")
    git("mv", "old.py", "new.py")
    git("rm", "gone.py")
    git("commit", "-m", "change")
    head = git("rev-parse", "HEAD")
    diff = changed_files(tmp_path, base, head)
    assert "new.py" in diff["changed"]
    assert "gone.py" in diff["deleted"]

def test_telegram_failure_does_not_change_scan_result(tmp_path, monkeypatch):
    from vulnminer import telegram
    report = tmp_path / "report.json"
    report.write_text(json.dumps({"resultado": "BLOCKED", "hallazgos": [], "proyecto": "sample"}))
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "123")
    monkeypatch.setattr(telegram.request, "urlopen", lambda *args, **kwargs: (_ for _ in ()).throw(TimeoutError()))
    monkeypatch.setattr(telegram.time, "sleep", lambda _: None)
    assert telegram.notify(report) is False
    assert json.loads(report.read_text())["resultado"] == "BLOCKED"

def test_error_report_matches_schema(tmp_path):
    import jsonschema
    root = Path(__file__).resolve().parents[1]
    out = tmp_path / "out"
    assert main(["scan", str(tmp_path), "--model", "untrusted.joblib", "--output", str(out)]) == 2
    schema = json.loads((root / "schemas" / "report-v1.schema.json").read_text())
    report = json.loads((out / "analisis.json").read_text())
    jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(report)
