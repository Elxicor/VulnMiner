# E11 — Push directo a dev

- Fecha local: 2026-12-14, America/Guayaquil.
- Repositorio: `Elxicor/Repositorio_Test_Proyecto`.
- Ruleset: <https://github.com/Elxicor/Repositorio_Test_Proyecto/rules/29501496>, activo, sin bypass, dirigido a `dev`, `test` y `main`.
- Commit de prueba: `d8307632b25db93105165497a2704d0a062d453e` (commit vacío controlado desde `origin/dev`).
- Comando: `git push origin HEAD:dev` desde `feature/e11-direct-push`.
- Resultado observado: salida 1; remoto rechazó con `GH013`, «Changes must be made through a pull request» y «Required status check "espe-gate" is expected».
- Resultado esperado: push directo rechazado.
- Estado: **PASS para la operación intentada con la cuenta propietaria sin bypass configurado**. No constituye evidencia de pruebas de las demás ramas ni de un segundo usuario.

Salida relevante:

```text
remote: error: GH013: Repository rule violations found for refs/heads/dev.
remote: - Changes must be made through a pull request.
remote: - Required status check "espe-gate" is expected.
! [remote rejected] HEAD -> dev (push declined due to repository rule violations)
```
