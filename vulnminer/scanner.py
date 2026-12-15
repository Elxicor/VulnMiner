"""Análisis de un proyecto: descubrimiento → segmentación → características → modelo → hallazgos (RF04-RF08)."""
import re, datetime, json, hashlib
from pathlib import Path
import numpy as np
from .discovery import discover_services, IGNORE_DIRS
from .model import load_bundle
from .paths import safe_path, walk_paths
from .sql_checks import python_sql_findings
from .taxonomy import TYPES, LABELS, CATEGORIES, OWASP_2025, OWASP_API_2023, SEVERITY_JUSTIFICATION

MAX_BYTES = 300_000
TEST_RX = re.compile(r"(^|/)(tests?|__tests__|spec|e2e)(/|$)|\.(test|spec)\.|(^|/)test_[^/]*\.py$|Test\.java$")

def classify(path: Path):
    """Devuelve (lenguaje, tipo de archivo) o None si el archivo no se analiza."""
    n, ext = path.name, path.suffix.lower()
    low = n.lower()
    if low.endswith((".min.js", ".d.ts")):
        return None
    if re.fullmatch(r"(?i)dockerfile(\..+)?|.+\.dockerfile", n):
        return "dockerfile", "config"
    if re.fullmatch(r"(?i)(docker-)?compose(\.[\w-]+)?\.ya?ml", n):
        return "compose", "config"
    if re.fullmatch(r"(?i)application(-[\w]+)?\.ya?ml|bootstrap\.ya?ml", n):
        return "yaml", "config"
    if re.fullmatch(r"(?i)application(-[\w]+)?\.properties", n):
        return "properties", "config"
    if low in ("package.json",):
        return "packagejson", "config"
    if low == "pom.xml":
        return "pomxml", "config"
    if re.fullmatch(r"(?i)requirements[\w.-]*\.txt", n):
        return "requirements", "config"
    if ext in (".yml", ".yaml", ".json") and re.search(r"openapi|swagger", low):
        return "openapi", "config"
    return {".py": ("python", "code"), ".js": ("javascript", "code"), ".mjs": ("javascript", "code"), ".cjs": ("javascript", "code"),
            ".ts": ("typescript", "code"), ".java": ("java", "code"),
            ".c": ("c", "code"), ".h": ("c", "code"), ".cpp": ("cpp", "code"), ".cc": ("cpp", "code"),
            ".cxx": ("cpp", "code"), ".hpp": ("cpp", "code"), ".hh": ("cpp", "code"), ".hxx": ("cpp", "code")}.get(ext)

_ANN = re.compile(r"^\s{0,4}@\w[\w.]*(\(.*\))?\s*$")
SIG = {
 "c": re.compile(r"^\s{0,4}(?:[\w:*&<>]+\s+)+\w+\s*\([^;]*\)\s*\{"),
 "cpp": re.compile(r"^\s{0,4}(?:[\w:*&<>]+\s+)+[\w:~]+\s*\([^;]*\)\s*(?:const\s*)?\{"),
 "python": re.compile(r"^\s{0,4}(@\w|def |async def |class )"),
 "javascript": re.compile(r"^\s{0,4}((async\s+)?function\b|(export\s+)?(const|let|var)\s+\w+\s*=\s*(async\s*)?(\(|function)|(app|router|server|api)\.(get|post|put|delete|patch|use|all)\(|module\.exports|exports\.|class\s)"),
 "typescript": re.compile(r"^\s{0,4}(@\w|export\s|(async\s+)?function\b|(public|private|protected|async)\s+\w+\s*\(|class\s|(app|router)\.(get|post|put|delete|patch|use)\()"),
 "java": re.compile(r"^\s{0,4}(@\w|(public|private|protected)\s+[^;=]*\(|(public|private|protected)?\s*(static\s+)?(final\s+)?class\s)"),
}

def segment(text, language, kind):
    """Divide un archivo en unidades de análisis (funciones/métodos en código, archivo completo o ventanas en configuración)."""
    lines = text.splitlines()
    if not lines:
        return []
    if kind == "config":
        if len(lines) <= 60:
            return [(1, len(lines), "\n".join(lines))]
        return [(i + 1, min(i + 30, len(lines)), "\n".join(lines[i:i + 30])) for i in range(0, len(lines), 15)]
    sig = SIG[language]
    starts = [0]
    for i, ln in enumerate(lines):
        if i == 0 or not sig.match(ln):
            continue
        prev = lines[i - 1]
        if (_ANN.match(prev) or prev.strip().startswith("@")) and not prev.strip().endswith("{"):
            continue
        starts.append(i)
    starts = sorted(set(starts)) + [len(lines)]
    spans = [(starts[k], starts[k + 1]) for k in range(len(starts) - 1)]
    merged = []
    for a, b in spans:                       # unir unidades diminutas con la siguiente
        if merged and (merged[-1][1] - merged[-1][0]) < 4:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    units = []
    for a, b in merged:
        if b - a > 45:
            for s in range(a, b, 15):
                e = min(s + 30, b)
                units.append((s + 1, e, "\n".join(lines[s:e])))
                if e == b:
                    break
        else:
            units.append((a + 1, b, "\n".join(lines[a:b])))
    return [u for u in units if sum(1 for l in u[2].splitlines() if l.strip()) >= 2]

def collect_files(service_path, root, include_tests=False, skip_dirs=(), omissions=None, recursive=True):
    def omit(path, reason):
        if omissions is not None:
            omissions.append({"archivo": path.relative_to(root).as_posix(), "motivo": reason})
    candidates = walk_paths(service_path, root, recursive=recursive)
    for p in sorted(candidates):
        if not safe_path(p, root):
            omit(p, "enlace_simbolico")
            continue
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        parts = set(p.relative_to(service_path).parts[:-1])
        if parts & IGNORE_DIRS or any(Path(d) in p.parents for d in skip_dirs):
            omit(p, "directorio_excluido")
            continue
        if not include_tests and TEST_RX.search(rel):
            omit(p, "pruebas_excluidas")
            continue
        c = classify(p)
        if not c:
            omit(p, "formato_no_soportado")
            continue
        try:
            size = p.stat().st_size
        except OSError:
            omit(p, "error_lectura")
            continue
        if size > MAX_BYTES:
            omit(p, "tamano_excedido")
            continue
        yield p, rel, c[0], c[1]

class Scanner:
    def __init__(self, model_path=None, threshold=None, standards=("owasp2025", "api2023")):
        self.b = load_bundle(model_path)
        self.vec, self.clf, self.type_clf = self.b["vectorizer"], self.b["clf"], self.b["type_clf"]
        self.thr = threshold if threshold is not None else self.b["threshold"]
        self.label_thresholds = self.b.get("label_thresholds", {}) if threshold is None else {}
        self.standards = set(standards)
        self.type_names = list(self.type_clf.classes_)

    def _proba(self, texts):
        X = self.vec.transform(texts)
        return np.asarray(self.clf.predict_proba(X)), self.type_clf.predict_proba(X)

    def _locate(self, text, p0):
        """Localización basada en el modelo: la línea cuya ausencia más reduce P(vulnerable)."""
        lines = text.split("\n")
        idx = [i for i, l in enumerate(lines) if l.strip() and not l.strip().startswith(("#", "//", "*", "/*"))]
        if len(idx) <= 1:
            return idx[0] if idx else 0
        variants = ["\n".join(l for j, l in enumerate(lines) if j != i) for i in idx]
        base = self._score([text])[0]
        drops = base - self._score(variants)
        return idx[int(np.argmax(drops))]

    def _score(self, texts):
        """Puntuación continua de 'vulnerable' (margen SVM o logit) para localizar la línea con mayor aporte."""
        X = self.vec.transform(texts)
        if hasattr(self.clf, "decision"):
            return self.clf.decision(X)[:, 0]
        p = np.clip(np.asarray(self.clf.predict_proba(X))[:, 0], 1e-6, 1 - 1e-6)
        return np.log(p / (1 - p))

    def _finding(self, svc, rel, lang, start, end, text, p, pt):
        thr = self.thr
        thresholds = getattr(self, "label_thresholds", self.b.get("label_thresholds", {}))
        labels = [l for j, l in enumerate(LABELS) if p[j + 1] >= thresholds.get(l, thr) and l in self.b["evaluated"]]
        # tipo de vulnerabilidad más probable cuyo mapeo OWASP sea compatible con las etiquetas predichas
        cand = [(pt[i], t) for i, t in enumerate(self.type_names) if t != "safe"]
        cand.sort(reverse=True)
        tipo = None
        for pr, t in cand:
            tl = set(TYPES[t]["a25"] + TYPES[t]["api"])
            if pr >= 0.15 and (not labels or tl & set(labels)):
                tipo = t; break
        origen = "modelo"
        if not labels and tipo and pt[self.type_names.index(tipo)] >= 0.5:     # respaldo: relación CWE→OWASP documentada
            labels = [l for l in TYPES[tipo]["a25"] + TYPES[tipo]["api"] if l in self.b["evaluated"]]
            origen = "mapeo CWE→OWASP (el modelo multietiqueta no superó el umbral)"
        off = self._locate(text, p[0])
        lines = text.split("\n")
        # La línea puede contener claves, tokens o datos personales; el reporte
        # conserva solo una indicación de ubicación, nunca código fuente.
        ev = "Línea señalada por el modelo; contenido omitido por privacidad"
        a25 = [l for l in labels if l in OWASP_2025] if "owasp2025" in self.standards else []
        api = [l for l in labels if l in OWASP_API_2023] if "api2023" in self.standards else []
        if tipo:
            T = TYPES[tipo]
            desc, cwe, sev, rec = T["name"], T["cwe"], T["severity"], T["recommendation"]
        else:
            names = "; ".join(CATEGORIES[l].split(" (")[0] for l in labels)
            desc = f"Patrón asociado con: {names}" if labels else "Patrón sospechoso sin evidencia suficiente para asignar categoría"
            cwe, sev, rec = "", "Media", "Revisar manualmente el fragmento y contrastarlo con la categoría OWASP indicada."
        status = "Requiere verificación" if (a25 or api) else "Pendiente de revisión"
        return dict(servicio=svc, archivo=rel, lenguaje=lang, linea=start + off, rango=[start, end], descripcion=desc,
                    evidencia=ev, owasp_top10_2025=a25, owasp_api_2023=api, cwe=cwe,
                    confianza=round(float(p[0]), 3), severidad=sev,
                    origen_categoria=origen, severidad_justificacion=SEVERITY_JUSTIFICATION[sev] + " Estimada por tipo de debilidad; no deriva de la confianza del modelo.",
                    recomendacion=rec, tipo_hallazgo="potencial", estado=status)

    def scan(self, root, include_tests=False, progress=None):
        root = Path(root).resolve()
        services = discover_services(root)
        svc_paths = [Path(s["path"]) for s in services]
        findings, n_files, per_service = [], 0, {}
        evaluated_files = set()
        omissions, read_errors = [], []
        targets = [(s["name"], Path(s["path"]), []) for s in services]
        if root not in svc_paths:
            targets.append(("(raíz/infraestructura)", root, svc_paths))
        for name, path, skip in targets:
            units = []
            files = 0
            iterator = collect_files(path, root, include_tests, skip, omissions,
                                     recursive=name != "(raíz/infraestructura)")
            for p, rel, lang, kind in iterator:
                try:
                    if not safe_path(p, root):
                        omissions.append({"archivo": rel, "motivo": "enlace_simbolico"})
                        continue
                    with p.open("rb") as source:
                        raw = source.read(MAX_BYTES + 1)
                    if len(raw) > MAX_BYTES:
                        omissions.append({"archivo": rel, "motivo": "tamano_excedido"})
                        continue
                    text = raw.decode("utf-8-sig")
                except (OSError, UnicodeError) as exc:
                    reason = "codificacion_invalida" if isinstance(exc, UnicodeError) else "error_lectura"
                    omissions.append({"archivo": rel, "motivo": reason})
                    read_errors.append(rel)
                    continue
                files += 1
                if lang == "python":
                    findings.extend(python_sql_findings(text, name, rel, self.standards))
                segments = segment(text, lang, kind)
                if not segments:
                    omissions.append({"archivo": rel, "motivo": "sin_unidades_evaluables"})
                for a, b, t in segments:
                    units.append((rel, lang, a, b, t))
                    evaluated_files.add(rel)
            if files == 0:
                continue
            n_files += files
            per_service[name] = dict(archivos=files, unidades=len(units), hallazgos=0)
            if not units:
                continue
            P, PT = self._proba([u[4] for u in units])
            for k, u in enumerate(units):
                if P[k, 0] >= self.thr:
                    f = self._finding(name, u[0], u[1], u[2], u[3], u[4], P[k], PT[k])
                    findings.append(f); per_service[name]["hallazgos"] += 1
            if progress:
                progress(name, files)
        findings.sort(key=lambda f: -f["confianza"])
        for f in findings:
            key = f"{f['archivo']}:{f['linea']}:{f['cwe']}:{f['descripcion']}"
            f["id"] = "VM-" + hashlib.sha256(key.encode()).hexdigest()[:12]
        # Las ventanas de contexto pueden solaparse. Un mismo punto y debilidad
        # conserva la predicción de mayor confianza, sin duplicar el hallazgo.
        unique = {}
        for finding in findings:
            unique.setdefault(finding["id"], finding)
        findings = list(unique.values())
        for data in per_service.values():
            data["hallazgos"] = 0
        for finding in findings:
            if finding["servicio"] in per_service:
                per_service[finding["servicio"]]["hallazgos"] += 1
        by_cat = {}
        for f in findings:
            for c in f["owasp_top10_2025"] + f["owasp_api_2023"]:
                by_cat[c] = by_cat.get(c, 0) + 1
        return dict(proyecto=root.name, ruta=str(root), fecha=datetime.datetime.now().isoformat(timespec="seconds"),
                    estandares=sorted(self.standards), umbral=self.thr, modelo=self.b["model_name"],
                    entrenado=self.b["trained_at"],
                    procedencia_modelo=self.b.get("provenance", {}),
                    modelo_sha256=self.b.get("provenance", {}).get("sha256"),
                    microservicios=[dict(**s, **per_service.get(s["name"], dict(archivos=0, unidades=0, hallazgos=0))) for s in services],
                    archivos_analizados=n_files, archivos_evaluados=sorted(evaluated_files), hallazgos=findings, por_categoria=by_cat,
                    archivos_omitidos=sorted(omissions, key=lambda item: (item["archivo"], item["motivo"])),
                    errores_lectura=sorted(set(read_errors) | {item["archivo"] for item in omissions if item["motivo"] == "error_lectura"}),
                    cobertura=dict(evaluadas=self.b["evaluated"], no_evaluadas=self.b["not_evaluated"]),
                    metricas_modelo=self.b["summary_test"],
                    aviso="Los hallazgos son potenciales: requieren verificación manual o dinámica; la confianza del modelo no equivale a severidad.")
