"""Flujo de promoción ESPE."""
def allowed(source, target, source_repo, target_repo):
    return source_repo == target_repo and ((source.startswith("feature/") and len(source) > 8 and target == "dev") or (source, target) in {("dev", "test"), ("test", "main")})
