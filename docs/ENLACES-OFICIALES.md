# Proyecto integrador DevSecOps — enlaces oficiales

Entrega: 15/12/2026 — Universidad de las Fuerzas Armadas ESPE.

## Repositorios

- [SecureShop — consumidor principal](https://github.com/Elxicor/Repositorio_Test_Proyecto).
- [VulnMiner — motor, SEMMA, notebooks y workflow reutilizable](https://github.com/Elxicor/VulnMiner).
- [Segundo consumidor](https://github.com/Elxicor/VulnMiner-Consumer-Demo), con [ejecución de reutilización](https://github.com/Elxicor/VulnMiner-Consumer-Demo/actions/runs/49348293519).

## Cierre validado del 14/12/2026

- [Versión estable de SecureShop](https://github.com/Elxicor/Repositorio_Test_Proyecto/tree/stable-4348be53d152).
- [Commit de ese cierre](https://github.com/Elxicor/Repositorio_Test_Proyecto/commit/4348be53d152c971cd0ad3b44098b821590d7a7d).
- [Motor utilizado en ese cierre](https://github.com/Elxicor/VulnMiner/tree/bee4bcb5854a7ba87bd6e679d70c179672658307).
- [Dev post-merge](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49432887344).
- [Test post-merge](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49434692428).
- [PR final de ese cierre: #27](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/27).
- [Main post-merge](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49437352985).
- [Registro automático](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49437352985/job/152178935221).
- [Reporte final de ese cierre](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49437352985/artifacts/16830789056).
- [Protecciones](https://github.com/Elxicor/Repositorio_Test_Proyecto/rules/29501496) y [etiquetas](https://github.com/Elxicor/Repositorio_Test_Proyecto/tags).

## Actualización del motor del 15/12/2026

- [Motor publicado con detección SQL y mejoras de entrenamiento, integridad y cobertura](https://github.com/Elxicor/VulnMiner/commit/98b905963461c1c6971832095c878a49e5542030).
- SHA propuesto para CI: `98b905963461c1c6971832095c878a49e5542030`.
- Estado verificado: el workflow de `dev` de SecureShop todavía referencia `bee4bcb5854a7ba87bd6e679d70c179672658307`. La actualización remota no se aplicó: la integración respondió HTTP 403 al crear la rama de actualización.
- [Parche preparado para SecureShop](actualizacion-secureshop.patch): actualiza las tres referencias del motor (workflow reutilizable, `tool_ref` y checkout post-merge).
- Aplicación local intentada en `Repositorio_Test_Proyecto`: el sistema rechazó escribir `.github/workflows/espe-security.yml` con `Permission denied`. Se comprobó que el workflow conservó sus referencias originales y que el repositorio consumidor no quedó modificado.
- [PR #33 de prueba SQL — no fusionar](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/33).
- [Ejecución original del PR #33](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49467017660): análisis aprobado sin hallazgos, notificación omitida; utilizó el motor anterior. No acredita la detección de la corrección nueva.
- Regresión local del código exacto del PR #33: `tests/test_sql_injection_regression.py`, resultado esperado `BLOCKED`, código 1 y CWE-89.

## Aplicar y comprobar la actualización

1. Crear una rama `feature/*` desde `dev` en SecureShop.
2. Aplicar el parche con `git apply --check <ruta>/actualizacion-secureshop.patch` y `git apply <ruta>/actualizacion-secureshop.patch`.
3. Crear el commit y abrir el PR hacia `dev`; revisar `espe-gate` y `policy-guard`. Los archivos del pipeline están protegidos y requieren el procedimiento de revisión correspondiente.
4. Tras integrar la actualización aprobada, incorporar `dev` en la rama de prueba del PR #33 para generar un nuevo evento `synchronize`. Revisar que el workflow combinado use el SHA nuevo.
5. Registrar los nuevos enlaces de análisis, bloqueo, artefacto JSON y recepción de Telegram. Mantener el PR #33 abierto sin fusionarlo.
6. Promover únicamente cambios seguros por `dev → test → main`; añadir el nuevo cierre y su etiqueta estable cuando sus ejecuciones hayan terminado.

## Escenarios

[Registro E01–E12](ESCENARIOS.md) y [matriz de trazabilidad](ESTADO-Y-TRAZABILIDAD.md). En el repositorio VulnMiner la ruta oficial es `docs/ESCENARIOS.md`.
