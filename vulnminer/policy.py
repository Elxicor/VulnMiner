"""Decisión de seguridad independiente de la predicción del modelo."""
from pathlib import Path
import os
import yaml
from .paths import safe_path

DEFAULT = {"schema_version": 1, "profile": "generic", "blocking_severities": ["Crítica", "Alta", "Media"], "minimum_coverage": 1, "analyzers": ["model"]}
ALLOWED = set(DEFAULT)

def load_config(root):
    path = Path(root) / ".vulnminer.yml"
    if not safe_path(path, root):
        raise ValueError("Configuración enlazada o fuera del proyecto no permitida")
    if not path.exists():
        obj = {}
    else:
        obj = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(obj, dict) or set(obj) - ALLOWED or (path.exists() and obj.get("schema_version") != 1):
        raise ValueError("Configuración inválida: esquema 1 y claves conocidas requeridas")
    config = {**DEFAULT, **obj}
    enforced_profile = os.getenv("VM_PROFILE")
    if enforced_profile and config["profile"] != enforced_profile:
        raise ValueError("El perfil del repositorio no coincide con el perfil exigido por CI")
    if config["profile"] not in {"generic", "espe"} or not isinstance(config["blocking_severities"], list) or not set(config["blocking_severities"]) <= {"Crítica", "Alta", "Media", "Baja"}:
        raise ValueError("Política de seguridad inválida")
    if not {"Crítica", "Alta"} <= set(config["blocking_severities"]):
        raise ValueError("La política no puede omitir severidades críticas y altas")
    if config["profile"] == "espe" and "Media" not in config["blocking_severities"]:
        raise ValueError("El perfil ESPE requiere bloqueo de severidad Media")
    if type(config["minimum_coverage"]) is not int or config["minimum_coverage"] < 1 or config["analyzers"] != ["model"]:
        raise ValueError("Cobertura o analizadores obligatorios inválidos")
    return config

def decide(report, config):
    if report.get("errores_lectura"):
        return "ERROR", 2
    if "diff" in report:
        if "archivos_modificados_compatibles" not in report or "archivos_modificados_evaluados" not in report:
            return "ERROR", 2
        expected = set(report["archivos_modificados_compatibles"])
        evaluated = set(report["archivos_modificados_evaluados"])
        if expected - evaluated or (expected and len(expected & evaluated) < config["minimum_coverage"]):
            return "ERROR", 2
    if report["archivos_analizados"] < config["minimum_coverage"]:
        return "ERROR", 2
    if sum(s.get("unidades", 0) for s in report.get("microservicios", [])) == 0:
        return "ERROR", 2
    valid_severities = {"Crítica", "Alta", "Media", "Baja"}
    if any(f.get("severidad") not in valid_severities for f in report["hallazgos"]):
        return "ERROR", 2
    blocking = [f for f in report["hallazgos"] if f["severidad"] in config["blocking_severities"]]
    for f in report["hallazgos"]:
        f["bloqueante"] = f in blocking
    report["hallazgos_bloqueantes"] = len(blocking)
    return ("BLOCKED", 1) if blocking else ("PASS", 0)
