"""RF06: descubrimiento automático de microservicios y tecnologías."""
import re
from pathlib import Path
from .paths import safe_path, walk_paths

IGNORE_DIRS = {".git", ".vulnminer-tool", "node_modules", "venv", ".venv", "env", "__pycache__", "target", "dist", "build", ".idea", ".vscode",
               ".mypy_cache", ".pytest_cache", ".gradle", "vendor", "coverage", ".next", ".nuxt", "site-packages", "reportes", "reports"}
MARKERS = {"package.json": "nodejs", "pom.xml": "java-maven", "build.gradle": "java-gradle", "build.gradle.kts": "java-gradle",
           "requirements.txt": "python", "pyproject.toml": "python", "Pipfile": "python", "setup.py": "python", "Dockerfile": "docker"}
CODE_EXT = {".py", ".js", ".ts", ".java", ".mjs", ".cjs", ".c", ".h", ".cpp", ".cc", ".cxx", ".hpp", ".hh", ".hxx"}

FRAMEWORKS = [("NestJS", r"@nestjs/"), ("Express", r"\"express\""), ("Spring Boot", r"spring-boot"), ("FastAPI", r"(?i)fastapi"),
              ("Flask", r"(?i)\bflask\b"), ("Django", r"(?i)\bdjango\b"), ("Next.js", r"\"next\"")]

def _read(p, limit=200_000, root=None):
    try:
        p = Path(p)
        if not safe_path(p, root if root is not None else p.parent):
            return ""
        with p.open("rb") as source:
            return source.read(limit).decode("utf-8", errors="ignore")
    except OSError:
        return ""

def _compose_contexts(root):
    """Directorios referenciados por docker-compose (build.context) → nombre del servicio."""
    out = {}
    for name in ("docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"):
        f = root / name
        if not safe_path(f, root) or not f.is_file():
            continue
        txt = _read(f, root=root)
        for m in re.finditer(r"^  ([\w.-]+):\s*\n((?:    .*\n|\s*\n)+)", txt, re.M):
            svc, body = m.group(1), m.group(2)
            b = re.search(r"build:\s*\n?\s*(?:context:\s*)?([^\s#]+)", body)
            if b and b.group(1) not in ("", "."):
                candidate = root / b.group(1)
                if not safe_path(candidate, root):
                    continue
                ctx = candidate.resolve()
                if ctx.is_dir() and root.resolve() in ctx.parents:
                    out[ctx] = svc
    return out

def _has_code(d, depth=3):
    for p in walk_paths(d, d):
        if any(part in IGNORE_DIRS for part in p.relative_to(d).parts):
            continue
        if safe_path(p, d) and p.is_file() and p.suffix in CODE_EXT:
            return True
    return False

def _stack(d):
    techs, text = set(), ""
    for f in d.iterdir() if d.is_dir() else []:
        if safe_path(f, d) and f.is_file() and f.name in MARKERS and MARKERS[f.name] != "docker":
            techs.add(MARKERS[f.name])
            text += _read(f, root=d)
    if not techs:
        exts = {p.suffix for p in walk_paths(d, d) if safe_path(p, d) and p.is_file() and not any(x in IGNORE_DIRS for x in p.relative_to(d).parts)}
        techs |= {n for e, n in ((".py", "python"), (".ts", "nodejs"), (".js", "nodejs"), (".java", "java"),
                                (".c", "c"), (".h", "c"), (".cpp", "cpp"), (".cc", "cpp"), (".cxx", "cpp"),
                                (".hpp", "cpp"), (".hh", "cpp"), (".hxx", "cpp")) if e in exts}
    fw = [n for n, rx in FRAMEWORKS if re.search(rx, text)]
    return sorted(techs), fw

def discover_services(root):
    root = Path(root).resolve()
    ctx = _compose_contexts(root)
    found = {}
    def visit(d, depth):
        if depth > 3:
            return
        for c in sorted(d.iterdir()):
            if not safe_path(c, root) or not c.is_dir() or c.name in IGNORE_DIRS or c.name.startswith("."):
                continue
            is_svc = c.resolve() in ctx or any(safe_path(c / m, root) and (c / m).is_file() for m in MARKERS)
            if is_svc:
                found[c.resolve()] = ctx.get(c.resolve(), c.name)
            else:
                visit(c, depth + 1)
    visit(root, 1)
    if not found:   # alternativa: carpetas de primer nivel con código fuente
        for c in sorted(root.iterdir()):
            if safe_path(c, root) and c.is_dir() and c.name not in IGNORE_DIRS and not c.name.startswith(".") and _has_code(c):
                found[c.resolve()] = c.name
    if not found and (any(safe_path(root / m, root) and (root / m).is_file() for m in MARKERS) or _has_code(root)):
        found[root] = root.name          # proyecto de un solo servicio
    services = []
    for path, name in found.items():
        techs, fw = _stack(path)
        services.append(dict(name=name, path=str(path), rel=str(path.relative_to(root)) or ".", technologies=techs, frameworks=fw))
    return sorted(services, key=lambda s: s["name"])
