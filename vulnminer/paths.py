"""Acceso a rutas del proyecto sin seguir enlaces ni puntos de reanálisis."""
from pathlib import Path
import stat


def is_link(path):
    try:
        info = Path(path).lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def safe_path(path, root):
    root = Path(root).absolute()
    path = Path(path).absolute()
    try:
        parts = path.relative_to(root).parts
        current = root
        if is_link(current):
            return False
        for part in parts:
            if part == "..":
                return False
            current = current / part
            if is_link(current):
                return False
        path.resolve().relative_to(root.resolve())
        return True
    except (ValueError, OSError, RuntimeError):
        return False


def walk_paths(base, root, recursive=True):
    if not safe_path(base, root):
        return
    for path in sorted(Path(base).iterdir()):
        yield path
        if recursive and safe_path(path, root) and path.is_dir():
            yield from walk_paths(path, root)
