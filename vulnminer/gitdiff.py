"""Selección diferencial con nombres NUL para evitar ambigüedad e inyección."""
import subprocess

def verify_checkout(root, head):
    """El análisis diferencial solo es válido para un checkout limpio del commit indicado."""
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE)
    if not head or head.startswith("-"):
        raise ValueError("Commit HEAD inválido")
    expected = git("rev-parse", "--verify", head + "^{commit}").strip()
    actual = git("rev-parse", "--verify", "HEAD^{commit}").strip()
    if expected != actual:
        raise ValueError("El checkout no corresponde al commit HEAD indicado")
    if git("status", "--porcelain", "--untracked-files=all", "--", ".", ":(exclude).vulnminer-tool").strip():
        raise ValueError("El proyecto contiene cambios o archivos sin seguimiento; se requiere un checkout limpio")

def changed_files(root, base, head):
    if not base or not head or base.startswith("-") or head.startswith("-"):
        raise ValueError("Referencias Git inválidas")
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE)
    merge_base = git("merge-base", base, head).decode().strip()
    raw = git("diff", "--name-status", "-z", "--find-renames", merge_base, head).split(b"\0")
    paths, deleted = set(), set()
    i = 0
    while i < len(raw) and raw[i]:
        status = raw[i].decode("ascii"); i += 1
        if status.startswith(("R", "C")):
            i += 1
        path = raw[i].decode("utf-8", "surrogateescape"); i += 1
        (deleted if status == "D" else paths).add(path)
    return {"merge_base": merge_base, "changed": sorted(paths), "deleted": sorted(deleted)}
