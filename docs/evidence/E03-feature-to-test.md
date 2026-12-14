# E03 — Salto de etapa

- Fecha local: 2026-12-14, America/Guayaquil.
- PR real: <https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/1>.
- Ejecución real: <https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49349970415>.
- Commit analizado: `f42f99505225945ca64f1f2981cc4822342bc9b1`.
- Rama origen: `feature/e11-direct-push`; destino: `test`.
- Resultado esperado: impedir integración por salto de etapa.
- Resultado observado: `vulnminer / branches` falló, `vulnminer / security-gate` falló y `espe-gate` falló; PR continúa abierto con merge deshabilitado. El análisis detectó además 97 hallazgos y su artefacto se conservó en la ejecución.
- Estado: **PASS** para el bloqueo del salto. Los otros fallos de esta ejecución (Maven sin permiso ejecutable y espera de Docker Compose ante un servicio semilla que termina con 0) se registraron y se corrigen en el [PR 2](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/2). No se atribuye el bloqueo exclusivamente a la política de ramas hasta ejecutar un PR con los demás controles satisfactorios.
