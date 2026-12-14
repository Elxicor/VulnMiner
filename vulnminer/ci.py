"""Comprobaciones de CI sin interpolar datos del PR en comandos shell."""
import os
import sys
from .branches import allowed
from .telegram import notify

def main():
    if sys.argv[1:] == ["branch"]:
        ok = allowed(os.getenv("GITHUB_HEAD_REF", ""), os.getenv("GITHUB_BASE_REF", ""), os.getenv("VM_HEAD_REPO", ""), os.getenv("GITHUB_REPOSITORY", ""))
        print("Flujo de ramas permitido" if ok else "Flujo de ramas bloqueado")
        return 0 if ok else 1
    if len(sys.argv) == 3 and sys.argv[1] == "notify":
        try:
            return 0 if notify(sys.argv[2]) else 1
        except Exception as e:
            print(f"Notificación fallida: {type(e).__name__}", file=sys.stderr); return 1
    return 2

if __name__ == "__main__":
    sys.exit(main())
