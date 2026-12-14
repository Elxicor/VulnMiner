"""Selección diferencial con nombres NUL para evitar ambigüedad e inyección."""
import subprocess

def changed_files(root, base, head):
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
