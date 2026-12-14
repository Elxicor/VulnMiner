# Estado verificable y trazabilidad (14-12-2026)

La especificación académica es `proyecto_integrador_segundo_parciall (1).pdf` (17 páginas). **Este documento no certifica cumplimiento total.** VulnMiner está publicado bajo GPL-2.0 en [Elxicor/VulnMiner](https://github.com/Elxicor/VulnMiner); la corrección diferencial es `v1.0.1` (`bee4bcb5854a7ba87bd6e679d70c179672658307`). Pasó [selftest y acción compuesta](https://github.com/Elxicor/VulnMiner/actions/runs/49347443263). El [segundo consumidor](https://github.com/Elxicor/VulnMiner-Consumer-Demo/actions/runs/49348293519) ejecutó el workflow genérico. En SecureShop, el [ruleset ESPE](https://github.com/Elxicor/Repositorio_Test_Proyecto/rules/29501496) protege `dev`, `test` y `main`; un push directo a `dev` fue rechazado con `GH013`. [E03](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/1) y [E04](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/3) quedaron bloqueados. [PR #2](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/2) pasó compilación, unitarias y stack, pero su análisis completo original bloqueó por hallazgos preexistentes. [PR #4](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/4) corrige contraseñas demo. @Dval05 es colaboradora activa y autora del [PR #5](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/5), ahora actualizado con CODEOWNERS, Maven, espera del stack y VulnMiner diferencial; la revisión previa debe renovarse tras los commits. [PR #6](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/6) actualiza dependencias de producción.

## Línea base

| Elemento | Resultado observado |
|---|---|
| Dataset | 3296 registros; 1704 seguros y 1592 vulnerables; 13 columnas; 0 fragmentos de código exactamente iguales. Java 1466, Python 619, JavaScript 563, TypeScript 237; otros formatos completan el total. **348 IDs de plantilla coinciden entre entrenamiento y prueba**, por lo que la evaluación original presenta contaminación. Ver `docs/auditoria_modelo.json`. |
| Modelo | SVM lineal con calibración Platt; artefacto original SHA-256 `ab94aa7ff391137de423a76c7a90ddf851b1feA0bcca865f109fa4c533d6c2b9` (comparación sin distinción de mayúsculas). Métricas **declaradas dentro del artefacto**, sin reevaluación independiente: F1 macro 0.9586, micro 0.9829. |
| Inferencia | TF-IDF de tokens y características manuales, modelo multietiqueta y clasificador de tipo. El modelo participa en el escaneo. |
| Riesgo | Dependencia de ejemplos sintéticos. Se fijó `scikit-learn==1.9.1` para coincidir con el artefacto. Una evaluación exploratoria separada por plantilla obtuvo F1 binario 0.7134 (regresión logística) y 0.7446 (SVM lineal), muy por debajo de la métrica declarada original; no son comparaciones directas porque el modelo original es multietiqueta y usó otra partición. Ver `docs/evaluacion_agrupada.json`. Sigue sin existir prueba de generalización en repositorios reales. |
| CLI original | `scan` devolvía 0 incluso con hallazgos. Corregido localmente. |
| SecureShop | Gateway Traefik, usuarios NestJS, productos Python, órdenes Java. Escaneo inicial: 97 filas y salida 1. Triaje actual: 6 filas de contraseña demo real (una duplicada), 31 falsos positivos comprobados y 60 pendientes. Ver `docs/evaluacion/TRIAJE-SECURESHOP.md`. La corrección de duplicados en ventanas solapadas produjo 93 hallazgos únicos en el análisis posterior de la rama de remediación, que sigue bloqueado. |
| Pruebas | `pytest`: 11 aprobadas localmente y en GitHub Actions. Última medición de cobertura antes de las pruebas adicionales: total 29 % incluyendo código heredado y entrenamiento; CLI nueva 70 %, política 81 %. Está por debajo del objetivo >80 % de componentes críticos. |

## Corrección diferencial v1.0.1

El workflow reutilizable invoca ahora `--mode diff` y obtiene el historial Git necesario. La CLI conserva `hallazgos_preexistentes` en el reporte y decide el bloqueo a partir de los archivos modificados; fallos del modelo o cobertura obligatoria siguen dando código 2. Prueba local con la comparación del PR #5: solo `.github/CODEOWNERS` modificado, 123 archivos evaluados, 92 hallazgos preexistentes visibles, 0 hallazgos atribuidos al PR, resultado PASS. Esta prueba local no equivale todavía a un check exitoso en GitHub.

## Estado consolidado al cierre

La [ejecución remota del PR #5](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49404305086) verificó el modo diferencial y permitió el merge. [E01](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/6) y [E06](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/11) pasaron todos los controles y se integraron. [E07](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/13) pasó todos los controles, pero el PR sigue abierto. E03, E04, E05, E08, E09 y E11 demostraron bloqueos. E02 produjo una alerta y E10 reejecutó exitosamente. E12 conservó el bloqueo; el registro detallado del fallo HTTP no fue accesible por API pública.

**CUMPLIDO Y VERIFICADO:** paquete/CLI, modelo real, taxonomía representada, códigos 0/1/2, JSON, análisis diferencial por archivo, GitHub Action y workflow reutilizable, segundo consumidor, ruleset con PR y `espe-gate`, E01–E06, E08–E11 en el alcance preciso de `docs/ESCENARIOS.md`.

**IMPLEMENTADO, PENDIENTE DE VERIFICACIÓN:** recepción visual de Telegram y ejecución operativa de `policy-guard`. El workflow está en `dev`, `test` y `main`; el ruleset 29501496 exige tanto `espe-gate` como `policy-guard`, sin bypass. La primera [ejecución de `policy-guard`](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49411136919) terminó `startup_failure` con cero jobs. El check obligatorio queda ausente y previene nuevas integraciones, pero la protección independiente aún no está verificada como funcional. El modo diferencial actual atribuye como nuevos hallazgos existentes si se edita su archivo.

**Actualización E07/E12:** [PR #13](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/13) se integró a `main` con merge SHA `543514f8830ba833bf94321a0bd8289e84b4541b`; [E12](evidence/E12-telegram-log-extract.txt) tiene log autenticado de fallo y gate bloqueado. Véase [evidencia Telegram consolidada](evidence/TELEGRAM-CONSOLIDADO.md).

**Cierre de `policy-guard` (14-12-2026):** GitHub anotó que el `startup_failure` se debía a la política predeterminada que bloquea `pull_request_target` en repositorios públicos. Se creó la política de Actions 33176, activa y limitada a `.github/workflows/policy-guard.yml`. La [ejecución 49412733359](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412733359) pasó para el PR #9 sin archivos protegidos; la [ejecución 49412838955](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412838955) falló para el PR #12 que modifica `.github/workflows/espe-security.yml`. El ruleset 29501496 mantiene `espe-gate` y `policy-guard` como checks obligatorios, con política estricta y sin bypass. Las notas anteriores sobre `startup_failure` describen el estado previo a esta corrección.

**NO CUMPLIDO:** evaluación exhaustiva de 60 hallazgos pendientes del escaneo histórico y evidencia de cobertura completa de todas las categorías OWASP. Estas limitaciones no se presentan como requisitos verificados.

## Matriz de requisitos del PDF

Estado: **Local** = implementado y comprobado localmente; **Parcial** = código o evidencia incompleta; **Pendiente** = no verificado. Las rutas son relativas a VulnMiner salvo mención expresa.

| ID | Sección/página | Requisito | Componente / archivo | Prueba o evidencia | Estado |
|---|---|---|---|---|---|
| R01 | 4.1/p3 | Proyecto de microservicios | SecureShop | `compose.yaml`, cuatro componentes | Parcial: no se ejecutó toda la aplicación |
| R02 | 4.1/p3 | GitHub como repositorio | VulnMiner y SecureShop | Repositorio público VulnMiner y remotos Git | Local y GitHub |
| R03 | 4.1/p3 | Modelo SEMMA integrado | `vulnminer/scanner.py`, notebooks | Escaneos locales | Local |
| R04 | 4.1/p3 | GitHub Actions | `.github/workflows/selftest.yml`, `security.yml` | [Selftest](https://github.com/Elxicor/VulnMiner/actions/runs/49347443263) y [workflow reutilizable en segundo consumidor](https://github.com/Elxicor/VulnMiner-Consumer-Demo/actions/runs/49348293519) | GitHub: genérico verificado; ESPE pendiente |
| R05 | 4.1/p3 | Telegram Bot API | Job `notify` del workflow reutilizable | [Paso de Telegram en GitHub Actions](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49400532845/job/152049167162) concluyó `success`; falta evidencia visual del chat | GitHub: llamada API verificada, entrega visual pendiente |
| R06 | 4.1/p3 | Comunicación de componentes | `vulnminer/cli.py` | Escaneo local | Parcial |
| R07 | 4.1/p3 | Trazabilidad de cambios y decisiones | `vulnminer/gitdiff.py`, reporte JSON | `docs/evidence/PR5-diff-local.json`: cambio exacto y hallazgos preexistentes | Local; GitHub pendiente de gate final |
| R08 | 4.2/p4 | Prohibir push directo a dev/test/main | Ruleset remoto | [Ruleset activo](https://github.com/Elxicor/Repositorio_Test_Proyecto/rules/29501496); push directo a `dev` rechazado `GH013` | GitHub: `dev` probado; `test`/`main` configurados |
| R09 | 4.2/p4 | Integrar solo mediante PR | Ruleset remoto | Push a `dev` rechazado con mensaje «Changes must be made through a pull request» | GitHub: `dev` probado |
| R10 | 4.2/p4 | Checks obligatorios | Ruleset remoto; `espe-gate` | API pública confirma `required_status_checks` con `espe-gate` | GitHub: configurado; verificación de PR pendiente |
| R11 | 4.2/p4 | Validar ramas origen/destino | `vulnminer/branches.py` | `test_branch_matrix` | Local |
| R12 | 4.2/p4 | Impedir salto de etapas | `vulnminer/branches.py`, workflow reutilizable | PR E03 y E04: `branches` y gate fallaron; ruleset bloqueó | GitHub para E03/E04; E05 pendiente |
| R13 | 4.2/p4 | Evitar bypass | Ruleset remoto | API confirma lista de bypass vacía; push del propietario rechazado | GitHub: verificado para push a `dev` |
| R14 | 4.2/p4 | Configurar checks requeridos | Ruleset remoto | API confirma `espe-gate` y `policy-guard`, política estricta, cero bypass; [snapshot](evidence/E07-ruleset-policy-guard.json) | Cumplido y verificado en GitHub |
| R15 | 4.2/p4 | Reejecutar al incorporar commits | Evento `pull_request synchronize` en consumidor | Sin ejecución remota | Pendiente |
| R16 | 4.2/p4 | Proteger pipeline y modelo | `policy-guard.yml`, política de Actions 33176, ruleset remoto | [Cambio ordinario aprobado](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412733359); [workflow modificado bloqueado](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412838955) | Cumplido y verificado en GitHub |
| R17 | 4.3/p6 | Identificar archivos modificados con git diff | `vulnminer/gitdiff.py` | `test_gitdiff_handles_rename_and_delete`; PR #5 local selecciona CODEOWNERS y preserva 92 hallazgos antiguos | Local verificado; remoto en progreso |
| R18 | 4.3/p6 | Ejecutar modelo por CLI con contexto | `vulnminer/cli.py`, `scanner.py` | Escaneo SecureShop | Local |
| R19 | 4.3/p6 | Reutilizar transformaciones SEMMA | `features.py`, artefacto | Escaneo local | Local |
| R20 | 4.3/p6 | OWASP Top 10 2025 y API | `taxonomy.py` | Catálogo local; fuente oficial no verificada en esta auditoría | Parcial |
| R21 | 4.3/p6-7 | JSON con campos mínimos | `cli.py`, `report.py`, `schemas/report-v1.schema.json` | JSON de SecureShop validado con `jsonschema` | Local |
| R22 | 4.3/p7 | Salidas 0,1,2 | `cli.py`, `policy.py` | 0 en segundo consumidor, 1 en SecureShop, 2 en tests | Local |
| R23 | 4.3/p7 | Error del análisis bloquea | `cli.py` | `test_error_keeps_report` | Local |
| R24 | 4.3/p7 | Conservar reportes | `cli.py` | `test_error_keeps_report` | Local |
| R25 | 4.4/p8 | Pipeline: evento, ramas, checkout, entorno, diff, modelo, política, pruebas, artefactos, notificación, checks | `.github/workflows/security.yml`; SecureShop `.github/workflows/espe-security.yml` | Jobs remotos de ramas, análisis, artefactos, compilación, stack, notificación y gate; promoción aún no probada | Parcial |
| R26 | Tabla 2/p9 | DEV: compilación, unitarias, integración, reportes, notificación | Consumidor SecureShop | [PR #2](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49350898663): build y stack exitosos; escáner y gate fallaron por hallazgos; notificación aislada ejecutada | Parcial |
| R27 | Tabla 2/p9 | TEST añade funcional, API, autenticación y autorización | Consumidor SecureShop | No conectado | Pendiente |
| R28 | Tabla 2/p9 | MAIN añade validación final | Consumidor SecureShop | No conectado | Pendiente |
| R29 | 4.5/p10-11 | Mensaje Telegram y secretos | `telegram.py`, job `notify` | Secretos instalados por usuario; [paso remoto](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49400532845/job/152049167162) success; sin captura de chat | Parcial |
| R30 | Tabla 3/p12 | E01–E12 | `docs/ESCENARIOS.md` | E01–E12 con PRs, runs y resultados reales; E02 sin captura de chat, E12 con log saneado | Parcial en evidencia visual de Telegram |
| R31 | 6/p15 | Entregables y evidencia | Carpeta proyecto | No está completa | Parcial |
| R32 | Tablas 4-5/p16 | Defensa tecnológica e individual | `docs/ESTADO-Y-TRAZABILIDAD.md` | Defensa individual aún no realizada | Pendiente |

## Condiciones externas para demostrar cumplimiento

1. Conservar evidencia de recepción en Telegram desde el job de notificación; secretos ya configurados por el usuario.
2. Terminar la ejecución de los PRs E01–E12 en GitHub y registrar URLs, SHAs, reportes y evidencias reales. Un escaneo local nunca prueba que GitHub bloquee un merge.
3. Obtener un revisor independiente autorizado para las aprobaciones obligatorias. El autor no puede aprobar sus propios PRs.

No se ha creado ninguna evidencia externa simulada.
