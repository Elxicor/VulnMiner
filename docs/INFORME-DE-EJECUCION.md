# Informe de ejecución verificable — 14 de diciembre de 2026

## Resumen y alcance

VulnMiner pasó de una entrega SEMMA con CLI de escaneo a un paquete con política de bloqueo, integridad del modelo, análisis diferencial, reportes JSON/HTML/SARIF, Docker, acción y workflow reutilizables. Se publicó en [GitHub](https://github.com/Elxicor/VulnMiner) bajo GPL-2.0-only; v1.0.1 corresponde a `bee4bcb5854a7ba87bd6e679d70c179672658307`. La acción compuesta y las pruebas pasaron en [GitHub Actions](https://github.com/Elxicor/VulnMiner/actions/runs/49347443263). El [segundo consumidor](https://github.com/Elxicor/VulnMiner-Consumer-Demo/actions/runs/49348293519) ejecutó el workflow reutilizable. **No cumple todavía íntegramente la especificación académica**: faltan escenarios remotos y verificaciones de promoción.

## Estado original y cambios

El original tenía cinco notebooks, dataset de 3296 registros, modelo multietiqueta, descubrimiento de microservicios y reportes JSON/HTML. Su CLI devolvía 0 también con vulnerabilidades. Se añadieron `policy.py`, `gitdiff.py`, `branches.py`, `telegram.py`, `ci.py`, integridad SHA-256, CLI revisada, esquema JSON, Dockerfile, `action.yml`, workflow reutilizable, pruebas y dos auditorías del modelo. No se eliminó el dataset ni los notebooks.

## Arquitectura resultante

```mermaid
flowchart LR
  R[Repositorio consumidor] --> D[Descubrimiento]
  D --> S[Segmentación]
  S --> F[TF-IDF y características]
  F --> M[Modelo SEMMA con SHA-256]
  M --> P[Política]
  P --> J[JSON / HTML / SARIF]
  J --> G[GitHub Actions]
  J --> T[Telegram, job aislado]
```

SecureShop ejecuta el workflow reutilizable y controles de compilación, pruebas unitarias, stack, API, autenticación y autorización. El [ruleset](https://github.com/Elxicor/Repositorio_Test_Proyecto/rules/29501496) exige `espe-gate` y revisión de CODEOWNERS. Los secretos de Telegram se usan solo en el job de notificación, separado del checkout del PR.

## Modelo y dataset

El artefacto original declara F1 macro 0.9586 y F1 micro 0.9829. La auditoría detectó 348 IDs de plantilla compartidos entre el split de entrenamiento y prueba. Una evaluación nueva **solo binaria** con separación por plantilla obtuvo F1 de prueba 0.7134 con regresión logística y 0.7446 con SVM lineal. Esta comparación no mide el mismo problema multietiqueta y no justifica reemplazar el modelo. Los resultados reproducibles están en `docs/auditoria_modelo.json` y `docs/evaluacion_agrupada.json`.

## Pruebas y escenarios

Se ejecutaron pruebas de ramas, reportes de error, integridad, configuración inválida, códigos 0/2, Git diff y fallo de Telegram simulado. En la última ejecución hubo 11 pruebas aprobadas localmente y en GitHub Actions; el reporte JSON de SecureShop pasó el esquema JSON. El escaneo de SecureShop produjo 97 hallazgos potenciales, código 1; el segundo consumidor local produjo 0 hallazgos, código 0. Docker ejecutó el escaneo de SecureShop y devolvió 1. El wheel se construyó y pudo importarse desde un directorio externo. La cobertura total medida antes de las últimas pruebas fue 29 %, por debajo del objetivo.

E03, E04 y E11 tienen evidencia de bloqueo real; los demás se mantienen pendientes hasta verificar los controles y resultados en GitHub. Un push directo a `dev` fue rechazado con `GH013`. Ver `docs/ESCENARIOS.md`. El usuario verificó el bot por PowerShell y el paso de notificación de un run remoto terminó correctamente; no se conservó aún captura del chat.

## OWASP y limitaciones

La taxonomía representa las diez categorías de Top 10:2025 y las diez de API Security:2023, pero el clasificador original declara tres categorías API sin evaluación. La representación no acredita detección completa. La cobertura real solo tiene evidencia de ejemplos de Java, JavaScript, TypeScript, Python y configuraciones presentes en el dataset. PHP, C#, Go, Kotlin y Ruby no tienen detector implementado. Se requieren validación de licencias y procedencia detallada del dataset, revisión de falsos positivos, partición multietiqueta por proyecto/plantilla y evaluación en proyectos independientes.

## Repositorios y acciones externas necesarias

SecureShop usa `Elxicor/Repositorio_Test_Proyecto`; `dev`, `test` y `main` están protegidas por el ruleset 29501496. El PR #5 de CODEOWNERS incorpora VulnMiner v1.0.1, Maven y espera del stack; requiere renovación de revisión humana tras los commits. PR #4 corrige una contraseña demo fija; PR #6 actualiza dependencias de producción. Falta ejecutar las promociones y escenarios pendientes con URLs, SHAs y reportes. `gh` CLI no está disponible; las consultas se realizan con GitHub API.

## Comandos de reproducción

```sh
python -m pip install .
python -m pytest -q tests
python scripts/audit_model.py
python scripts/evaluate_grouped.py
vulnminer scan ../secure-shop --output reportes/secure-shop --format all
vulnminer scan examples/second-consumer --output reportes/second-consumer --format all
docker build -t vulnminer:local .
```

## Inventario de entregables

Código en `vulnminer/`; modelo y manifiesto en `vulnminer/model_store/`; cinco notebooks en `notebooks/`; dataset en `data/`; wheel en `dist/`; workflow en `.github/workflows/security.yml`; acción en `action.yml`; Dockerfile en raíz; reportes locales en `reportes/`; esquema en `schemas/`; pruebas en `tests/`; evidencias GitHub en `docs/evidence/`. Faltan pruebas remotas de varios escenarios y acuse visual de Telegram.

## Criterios del docente (Tablas 4 y 5)

Actualización de cierre: [PR #6](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/6), [PR #11](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/11) y [PR #13](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/13) se integraron, en orden, a `dev`, `test` y `main` tras checks exitosos. E07 tiene merge SHA `543514f8830ba833bf94321a0bd8289e84b4541b`. [E08](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49408138497) confirmó error de integridad y salida 2. [E12](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49408424289) confirmó gate bloqueado con Chat ID inválido; el [log autenticado saneado](evidence/E12-telegram-log-extract.txt) registra `Telegram notification failed` y salida 1. El [registro completo](ESCENARIOS.md) distingue evidencias verificadas y pendientes. Las afirmaciones antiguas de este informe deben leerse con esta actualización.

El ruleset activo 29501496 exige `espe-gate` y `policy-guard`, sin bypass. La [primera ejecución de `policy-guard`](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49411136919) y un [segundo intento en E09](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49411843094) terminaron `startup_failure` antes de crear jobs. No se obtuvo diagnóstico del servicio por la API de runs; la credencial Git disponible permitió leer logs y actualizar el ruleset, pero rechazó `rerun` con HTTP 403. El check requerido ausente impide nuevos merges: **la protección es fail-closed, pero su funcionamiento no está verificado**. Debe resolverse este bloqueo externo antes de afirmar que el proyecto está listo para nuevas integraciones. Falta asimismo evidencia visual auténtica del chat Telegram. No se ha desactivado el ruleset ni se han integrado ramas de fallos controlados.

**Resolución final de `policy-guard`:** La [anotación de GitHub](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49411843094) identificó la restricción predeterminada de `pull_request_target` para repositorios públicos. La política de Actions 33176 habilitó ese evento exclusivamente para `.github/workflows/policy-guard.yml`. El [run 49412733359](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412733359) terminó `success` al revisar un PR sin archivos protegidos. El [run 49412838955](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412838955) terminó `failure` al detectar un cambio de `.github/workflows/espe-security.yml`; el PR permanece abierto y bloqueado. API verificó de nuevo el ruleset activo 29501496: `espe-gate` y `policy-guard` exigidos, actualización estricta, cero bypass. El párrafo anterior es histórico y su bloqueo quedó resuelto. La limitación de evidencia visual del chat Telegram permanece; los logs autenticados demuestran invocación correcta y error controlado, no recepción visual.

| Criterio | Máximo | Evidencia disponible | Estado |
|---|---:|---|---|
| Arquitectura y organización | 1.00 | Código modular y diagrama parcial | Parcial |
| Gestión y protección de ramas | 2.00 | Validador local; `main` remoto sin protección | Pendiente |
| Modelo y clasificación | 2.00 | Escaneos, auditoría SEMMA, taxonomía | Parcial |
| Pipeline GitHub Actions | 2.00 | Workflow preliminar sin ejecución | Pendiente |
| Telegram | 1.00 | Módulo local sin envío real | Pendiente |
| Escenarios y evidencias | 1.00 | Pruebas locales; E01–E12 sin ejecución remota | Pendiente |
| Documentación y entregables | 1.00 | README, matrices y guías parciales | Parcial |
| Dominio conceptual DevSecOps | 1.00 | Defensa individual no evaluada | Pendiente |
| Arquitectura y ramas en defensa | 2.00 | Defensa individual no evaluada | Pendiente |
| Modelo y OWASP en defensa | 2.00 | Defensa individual no evaluada | Pendiente |
| Modificación de workflows en defensa | 2.00 | Defensa individual no evaluada | Pendiente |
| Demostración de escenarios en defensa | 2.00 | Defensa individual no evaluada | Pendiente |
| Argumentación y solución de problemas | 1.00 | Defensa individual no evaluada | Pendiente |

La tabla no asigna calificación estimada; registra únicamente máximos y evidencia verificable.
