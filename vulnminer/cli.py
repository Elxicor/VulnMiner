"""CLI: 0 PASS, 1 BLOCKED, 2 ERROR."""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone
from . import __version__
from .model import MODEL_PATH
from .policy import load_config, decide
from .report import write_json, write_html

def parser():
    p = argparse.ArgumentParser(prog="vulnminer")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan", help="Analiza código; retorna 0/1/2")
    s.add_argument("path", nargs="?", default=".")
    s.add_argument("--mode", choices=["full", "diff"], default="full")
    s.add_argument("--base")
    s.add_argument("--head")
    s.add_argument("--format", choices=["json", "html", "sarif", "all"], default="json")
    s.add_argument("--output", default="reportes")
    s.add_argument("--model")
    s.add_argument("--threshold", type=float)
    s.add_argument("--include-tests", action="store_true")
    for name in ("discover", "validate-config", "init"):
        cmd = sub.add_parser(name); cmd.add_argument("path", nargs="?", default=".")
        if name == "init":
            cmd.add_argument("--profile", choices=["generic", "espe"], default="generic")
            cmd.add_argument("--dry-run", action="store_true")
            cmd.add_argument("--tool-repository")
            cmd.add_argument("--tool-ref")
    for name in ("version", "info", "doctor"):
        sub.add_parser(name)
    sub.add_parser("notify").add_argument("report")
    return p

def _git(root, *args):
    try:
        return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.DEVNULL).decode().strip()
    except (OSError, subprocess.CalledProcessError):
        return None

def _sarif(report, path):
    results = [{"ruleId": f["cwe"] or "VULNMINER", "level": "error" if f.get("bloqueante") else "warning", "message": {"text": f["descripcion"]}, "locations": [{"physicalLocation": {"artifactLocation": {"uri": f["archivo"]}, "region": {"startLine": max(1, f["linea"])}}}]} for f in report["hallazgos"]]
    path.write_text(json.dumps({"version": "2.1.0", "$schema": "https://json.schemastore.org/sarif-2.1.0.json", "runs": [{"tool": {"driver": {"name": "VulnMiner", "version": __version__, "rules": []}}, "results": results}]}, ensure_ascii=False, indent=2), encoding="utf-8")

def main(argv=None):
    a = parser().parse_args(argv)
    if a.cmd == "version":
        print(__version__); return 0
    if a.cmd == "doctor":
        print(json.dumps({"model_exists": MODEL_PATH.exists(), "git": bool(_git(Path.cwd(), "--version"))})); return 0
    if a.cmd == "info":
        from .model import load_bundle
        try:
            b = load_bundle(); print(json.dumps({"model": b["model_name"], "metrics_original": b["summary_test"], "evaluated": b["evaluated"]}, ensure_ascii=False)); return 0
        except Exception as e:
            print(f"error: {e}", file=sys.stderr); return 2
    if a.cmd == "notify":
        from .telegram import notify
        try:
            return 0 if notify(a.report) else 2
        except Exception as e:
            print(f"error de notificación: {type(e).__name__}", file=sys.stderr); return 2
    root = Path(a.path).resolve()
    if not root.is_dir():
        print("error: directorio inexistente", file=sys.stderr); return 2
    if a.cmd == "init":
        if bool(a.tool_repository) != bool(a.tool_ref):
            print("error: --tool-repository y --tool-ref deben indicarse juntos", file=sys.stderr); return 2
        if a.tool_repository and (not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", a.tool_repository) or not re.fullmatch(r"[0-9a-f]{40}", a.tool_ref)):
            print("error: repositorio o SHA inválido", file=sys.stderr); return 2
        target = root / ".vulnminer.yml"
        data = f"schema_version: 1\nprofile: {a.profile}\nblocking_severities: [Crítica, Alta, Media]\nminimum_coverage: 1\nanalyzers: [model]\n"
        if not target.exists():
            if not a.dry_run:
                target.write_text(data, encoding="utf-8")
            print(data if a.dry_run else str(target))
        if a.tool_repository:
            branches = "[dev, test, main]" if a.profile == "espe" else "[main]"
            workflow = ("name: VulnMiner Security\n"
                        "on:\n  pull_request:\n    branches: " + branches + "\n    types: [opened, synchronize, reopened]\n"
                        "permissions:\n  contents: read\n"
                        "jobs:\n  security:\n    uses: " + a.tool_repository + "/.github/workflows/security.yml@" + a.tool_ref + "\n"
                        "    with:\n      tool_repository: " + a.tool_repository + "\n      tool_ref: " + a.tool_ref + "\n")
            wf = root / ".github" / "workflows" / "vulnminer.yml"
            if not wf.exists():
                if not a.dry_run:
                    wf.parent.mkdir(parents=True, exist_ok=True); wf.write_text(workflow, encoding="utf-8")
                print(workflow if a.dry_run else str(wf))
        return 0
    if a.cmd == "discover":
        from .discovery import discover_services
        print(json.dumps(discover_services(root), ensure_ascii=False, indent=2)); return 0
    if a.cmd == "validate-config":
        try:
            print(json.dumps(load_config(root), ensure_ascii=False)); return 0
        except Exception as e:
            print(f"error: {e}", file=sys.stderr); return 2
    out = Path(a.output).resolve(); out.mkdir(parents=True, exist_ok=True)
    report = {"schema_version": 1, "proyecto": root.name, "fecha": datetime.now(timezone.utc).isoformat(), "resultado": "ERROR", "codigo_salida": 2, "errores": [], "hallazgos": [], "archivos_analizados": 0, "commit_base": a.base, "commit_analizado": a.head or _git(root, "rev-parse", "HEAD"), "pull_request": os.getenv("GITHUB_PR_NUMBER"), "rama_origen": os.getenv("GITHUB_HEAD_REF"), "rama_destino": os.getenv("GITHUB_BASE_REF"), "ejecucion": os.getenv("GITHUB_RUN_ID"), "version": __version__}
    code = 2
    try:
        if a.model:
            raise ValueError("Modelos externos no confiables no admitidos")
        if a.threshold is not None and not 0 < a.threshold < 1:
            raise ValueError("Umbral fuera de (0,1)")
        if a.mode == "diff":
            if not a.base or not a.head:
                raise ValueError("El modo diff requiere --base y --head")
            from .gitdiff import verify_checkout
            verify_checkout(root, a.head)
        config = load_config(root); report["politica"] = config
        report["modelo_sha256"] = hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()
        from .scanner import Scanner
        report.update(Scanner(threshold=a.threshold).scan(root, include_tests=a.include_tests))
        if report.get("errores_lectura"):
            report["errores"].append("No se pudieron leer íntegramente estos archivos: " + ", ".join(report["errores_lectura"]))
        report["fecha"] = datetime.now(timezone.utc).isoformat()
        if a.mode == "diff":
            from .gitdiff import changed_files
            diff = changed_files(root, a.base, a.head); report["diff"] = diff
            changed = set(diff["changed"])
            report["hallazgos_preexistentes"] = [f for f in report["hallazgos"] if f["archivo"] not in changed]
            report["hallazgos"] = [f for f in report["hallazgos"] if f["archivo"] in changed]
            from .coverage import differential_coverage
            from .scanner import classify
            report.update(differential_coverage(
                changed, report["archivos_evaluados"],
                [path for path in changed if classify(Path(path))],
            ))
            if report["archivos_modificados_no_evaluados"]:
                report["errores"].append("Archivos compatibles modificados sin evaluar: " + ", ".join(report["archivos_modificados_no_evaluados"]))
        status, code = decide(report, config)
        report["resultado"] = status; report["codigo_salida"] = code
        if code == 2:
            report["errores"].append("Cobertura insuficiente, ninguna unidad evaluable o severidad de hallazgo inválida")
    except Exception as e:
        report["errores"].append(f"{type(e).__name__}: {e}")
        print(f"error: {e}", file=sys.stderr)
    finally:
        write_json(report, out / "analisis.json")
        if a.format in ("sarif", "all"):
            _sarif(report, out / "analisis.sarif")
        if a.format in ("html", "all") and "microservicios" in report:
            write_html(report, out / "analisis.html")
    print(f"{report['resultado']}: {len(report['hallazgos'])} hallazgos; reporte {out / 'analisis.json'}")
    return code

if __name__ == "__main__":
    sys.exit(main())
