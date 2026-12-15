# Matriz de trazabilidad y estado de entrega

Actualización 15/12/2026: el motor con las mejoras actuales está publicado en `98b905963461c1c6971832095c878a49e5542030`. La integración de ese motor en SecureShop está pendiente de aplicar el [parche preparado](actualizacion-secureshop.patch) mediante PR. El intento de crear la rama remota recibió HTTP 403. El PR #33 de prueba SQL tuvo resultado PASS sin hallazgos con el motor anterior; su repetición con el motor corregido está pendiente. Véase el [índice de enlaces oficiales](ENLACES-OFICIALES.md). Las tablas de cierre siguientes conservan la referencia histórica del 14/12/2026.

Fecha de referencia: 14/12/2026. Especificación: PDF oficial, 17 páginas. Versión del motor: [v1.0.1](https://github.com/Elxicor/VulnMiner/tree/v1.0.1), SHA `bee4bcb5854a7ba87bd6e679d70c179672658307`. SecureShop: versión final `4348be53d152c971cd0ad3b44098b821590d7a7d`; E07 histórico `543514f8830ba833bf94321a0bd8289e84b4541b`.

## Estado consolidado

E01, E06 y E07 se integraron en orden. E02–E12 se ejecutaron según el [registro de escenarios](ESCENARIOS.md). E02 y E08 tienen ahora evidencia visual de Telegram; E12 registra error real de envío y bloqueo. El ruleset 29501496 exige PR, `espe-gate` y `policy-guard`, según la exportación final. El startup_failure inicial fue resuelto mediante la política de Actions 33176; las dos ejecuciones finales del guard comprobaron aprobación y rechazo. La promoción definitiva se completó mediante PR #26 y #27, con mantenimiento autorizado y protecciones restauradas; véase el cierre de versión estable. No se declara cumplimiento técnico absoluto.

## Línea base y resultados del modelo

| Elemento | Resultado observado |
|---|---|
| Dataset | 3296 registros; 1704 seguros y 1592 vulnerables; 13 columnas; 0 fragmentos de código exactamente iguales. Java 1466, Python 619, JavaScript 563, TypeScript 237; otros formatos completan el total. **348 IDs de plantilla coinciden entre entrenamiento y prueba**, por lo que la evaluación original presenta contaminación. Ver `docs/auditoria_modelo.json`. |
| Modelo | SVM lineal con calibración Platt; artefacto original SHA-256 `ab94aa7ff391137de423a76c7a90ddf851b1feA0bcca865f109fa4c533d6c2b9` (comparación sin distinción de mayúsculas). Métricas **declaradas dentro del artefacto**, sin reevaluación independiente: F1 macro 0.9586, micro 0.9829. |
| Inferencia | TF-IDF de tokens y características manuales, modelo multietiqueta y clasificador de tipo. El modelo participa en el escaneo. |
| Riesgo | Dependencia de ejemplos sintéticos. Se fijó `scikit-learn==1.9.1` para coincidir con el artefacto. Una evaluación exploratoria separada por plantilla obtuvo F1 binario 0.7134 (regresión logística) y 0.7446 (SVM lineal), muy por debajo de la métrica declarada original; no son comparaciones directas porque el modelo original es multietiqueta y usó otra partición. Ver `docs/evaluacion_agrupada.json`. La evaluación no acredita generalización multietiqueta en proyectos independientes. |
| CLI original | `scan` devolvía 0 incluso con hallazgos. Corregido en v1.0.1. |
| SecureShop | Gateway Traefik, usuarios NestJS, productos Python, órdenes Java. Escaneo inicial: 97 filas y salida 1. Triaje actual: 6 filas de contraseña demo real (una duplicada), 31 falsos positivos comprobados y 60 pendientes. Ver `docs/evaluacion/TRIAJE-SECURESHOP.md`. La corrección de duplicados en ventanas solapadas produjo 93 hallazgos únicos en el análisis posterior de la rama de remediación, que sigue bloqueado. |
| Pruebas | `pytest`: 11 aprobadas localmente y en GitHub Actions. Última medición de cobertura antes de las pruebas adicionales: total 29 % incluyendo código heredado y entrenamiento; CLI nueva 70 %, política 81 %. Está por debajo del objetivo >80 % de componentes críticos. |

## Matriz de requisitos

**Verificado**: existe evidencia de ejecución en el alcance indicado. **Parcial**: cobertura o automatización incompleta. **Pendiente**: no implementado o no demostrado. Las rutas de componentes corresponden a los repositorios incluidos.

| ID | Sección/página | Requisito | Componente / archivo | Prueba o evidencia | Estado |
|---|---|---|---|---|---|
| R01 | 4.1/p3 | Proyecto de microservicios | SecureShop | `compose.yaml`; [stack de E07](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49408642237) con pruebas de comunicación y negocio | Verificado |
| R02 | 4.1/p3 | GitHub como repositorio | VulnMiner y SecureShop | Repositorios y commits en el inventario | Verificado |
| R03 | 4.1/p3 | Modelo SEMMA integrado | `vulnminer/scanner.py`, notebooks | Modelo SEMMA en el escaneo local y job analyze de E02 | Verificado |
| R04 | 4.1/p3 | GitHub Actions | `.github/workflows/selftest.yml`, `security.yml` | [Selftest](https://github.com/Elxicor/VulnMiner/actions/runs/49347443263) y [E07](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49408642237) | Verificado |
| R05 | 4.1/p3 | Telegram Bot API | Job `notify` del workflow reutilizable | [E02](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49407284484) y capturas de recepción E02/E08 | Verificado |
| R06 | 4.1/p3 | Comunicación de componentes | `vulnminer/cli.py` | Pruebas de stack E07, análisis, reporte y Telegram E02 | Verificado |
| R07 | 4.1/p3 | Trazabilidad de cambios y decisiones | `vulnminer/gitdiff.py`, reporte JSON | JSON, commits, PR y runs; [PR #5 diferencial](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49404305086) | Verificado |
| R08 | 4.2/p4 | Prohibir push directo a dev/test/main | Ruleset remoto | [Ruleset](https://github.com/Elxicor/Repositorio_Test_Proyecto/rules/29501496); E11 rechazo GH013 en dev | Configurado en las tres; probado en dev |
| R09 | 4.2/p4 | Integrar solo mediante PR | Ruleset remoto | Ruleset PR obligatorio; merges E01/E06/E07 | Verificado |
| R10 | 4.2/p4 | Checks obligatorios | Ruleset remoto; `espe-gate` | Ruleset exige espe-gate y policy-guard; ejecuciones reales | Verificado por controles individuales |
| R11 | 4.2/p4 | Validar ramas origen/destino | `vulnminer/branches.py` | E03–E05 y test_branch_matrix | Verificado |
| R12 | 4.2/p4 | Impedir salto de etapas | `vulnminer/branches.py`, workflow reutilizable | E03, E04, E05: branches y espe-gate fallaron | Verificado |
| R13 | 4.2/p4 | Evitar bypass | Ruleset remoto | Ruleset sin bypass según exportación final y E11 | Verificado en alcance E11 |
| R14 | 4.2/p4 | Configurar checks requeridos | Ruleset remoto | Configuración final y policy-guard aprobado/rechazado | Verificado; PR #26 pasó ambos checks y mantenimiento de PR #27 restaurado |
| R15 | 4.2/p4 | Reejecutar al incorporar commits | Evento `pull_request synchronize` en consumidor | [E10](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49407614979) reejecutado tras commit correctivo | Verificado |
| R16 | 4.2/p4 | Proteger pipeline y modelo | `policy-guard.yml`, política de Actions 33176, ruleset remoto | [Guard PASS](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412733359) y [guard FAIL](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412838955); SHA del motor fijado | Verificado para casos probados; mantenimiento rígido |
| R17 | 4.3/p6 | Identificar archivos modificados con git diff | `vulnminer/gitdiff.py` | PR #5 diferencial local y [remoto](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49404305086); renombres/eliminaciones en tests | Verificado por archivo; cobertura contextual limitada |
| R18 | 4.3/p6 | Ejecutar modelo por CLI con contexto | `vulnminer/cli.py`, `scanner.py` | CLI invocada en Actions; contexto del repositorio y E02 | Verificado |
| R19 | 4.3/p6 | Reutilizar transformaciones SEMMA | `features.py`, artefacto | Características y artefacto entrenado reutilizados | Implementado |
| R20 | 4.3/p6 | OWASP Top 10 2025 y API | `taxonomy.py` | Taxonomía de 20 categorías; 17 evaluadas históricamente; API6/9/10 sin evaluación suficiente | Parcial en cobertura de detección |
| R21 | 4.3/p6-7 | JSON con campos mínimos | `cli.py`, `report.py`, `schemas/report-v1.schema.json` | Esquema JSON y reportes disponibles; revisar valores no aplicables | Implementado y validado en casos probados |
| R22 | 4.3/p7 | Salidas 0,1,2 | `cli.py`, `policy.py` | E01 salida 0; E02 salida 1; E08 salida 2 | Verificado |
| R23 | 4.3/p7 | Error del análisis bloquea | `cli.py` | E08 y E12 bloquean security-gate y espe-gate | Verificado |
| R24 | 4.3/p7 | Conservar reportes | `cli.py` | Artefactos de E02 y E08; extracción JSON local | Verificado |
| R25 | 4.4/p8 | Pipeline: evento, ramas, checkout, entorno, diff, modelo, política, pruebas, artefactos, notificación, checks | `.github/workflows/security.yml`; SecureShop `.github/workflows/espe-security.yml` | Jobs remotos de análisis, build, stack, artefactos, gates y notificación | Verificado para escenarios; ver R33/R34 |
| R26 | Tabla 2/p9 | DEV: compilación, unitarias, integración, reportes, notificación | Consumidor SecureShop | [E01](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49407048930) build y stack pasan antes del merge | Verificado antes y después del merge; véase R33 |
| R27 | Tabla 2/p9 | TEST añade funcional, API, autenticación y autorización | Consumidor SecureShop | [E06](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49407886573) build, stack y security-gate exitosos | Verificado |
| R28 | Tabla 2/p9 | MAIN añade validación final | Consumidor SecureShop | [E07](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49408642237) análisis y pruebas completas; validación final adicional en run 49437352985 | Verificado; ver R34 |
| R29 | 4.5/p10-11 | Mensaje Telegram y secretos | `telegram.py`, job `notify` | Secretos configurados; capturas E02/E08, log E12; sin checkout PR en notify | Verificado para casos probados |
| R30 | Tabla 3/p12 | E01–E12 | `docs/ESCENARIOS.md` | ESCENARIOS.md: 12 escenarios; capturas E02/E08; log E12 | Verificado en alcance registrado |
| R31 | 6/p15 | Entregables y evidencia | Carpeta proyecto | Código, modelo, workflows, diagrama, documentación, reportes, reglas y evidencias | Disponibles; limitaciones explícitas |
| R32 | Tablas 4-5/p16 | Defensa tecnológica e individual | `docs/ESTADO-Y-TRAZABILIDAD.md` | Guía de demostración y defensa; exposición individual no realizada | Preparado; evaluación docente pendiente |
| R33 | 5.4/p14 | Controles sobre dev después del merge | espe-security.yml | Evento push: run 49432887344 success | Verificado |
| R34 | 5.6/p15 | Validación final específica y registro de versión estable | espe-security.yml, PR #27 | Origen test, validación por SHA, checks y registro automático: run 49437352985 | Verificado |
| R35 | 4.4/p8; 5.5/p14 | Cobertura y regresiones de seguridad | scanner.py, CLI, política | Modo diff por archivo, preexistentes visibles; no evaluación exhaustiva de todos los archivos y categorías | Parcial |

## Pendientes técnicos y límites

- R33: cerrado mediante ejecución post-merge de dev 49432887344.
- R34: cerrado mediante ejecución 49437352985 y registro automático de stable-4348be53d152.
- R20/R35: cobertura limitada y 60 filas pendientes de triaje; una predicción no es una vulnerabilidad confirmada. El análisis diferencial decide por archivo, no por regresión semántica.
- `policy-guard` bloquea también cambios legítimos en rutas protegidas; cualquier mantenimiento requiere un procedimiento administrativo autorizado y verificable.
- La participación individual se acredita mediante commits/PR reales; la defensa individual corresponde a la evaluación docente.

La documentación incorpora la referencia al workflow remoto final; el código de aplicación y el modelo se conservaron.


## Cierre de la versión estable (14/12/2026, hora Ecuador)

| Etapa | SHA / PR | Evidencia | Resultado |
|---|---|---|---|
| Dev integrado | `b3d1dada0c275b0028394ae78fd2d1c76cd56560` | [run 49432887344](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49432887344) | success |
| Test integrado | `1646bfefe0e8bae7efd22876f03e6e6807435bc2` (PR #26) | [run 49434692428](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49434692428) | success |
| Promoción a main | PR #27, SHA origen `1646bfefe0e8bae7efd22876f03e6e6807435bc2` | [run 49435375884](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49435375884) | controles del workflow success; guard bloqueó el cambio de archivo protegido |
| Main integrado | `4348be53d152c971cd0ad3b44098b821590d7a7d` | [run 49437352985](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49437352985) | success |
| Registro automático | `stable-4348be53d152` | [job 152178935221](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49437352985/job/152178935221) | `Registered stable-4348be53d152 201` |

El mantenimiento de PR #27 se autorizó para el SHA exacto de test mediante el estado `maintenance-review`. Se sustituyó temporalmente `policy-guard` por ese estado, manteniendo `espe-gate`, reglas activas, PR y checks estrictos, sin bypass. Tras el merge se restauró la configuración original; la salida de administración aportada por el propietario confirma `active`, lista de bypass vacía, `strict_required_status_checks_policy: true`, y checks `espe-gate` y `policy-guard`. La validación final de procedencia comprobó la configuración restaurada y el éxito del SHA de test. Esta excepción de mantenimiento no es una aprobación ordinaria del guard.

El reporte auténtico del run final (artefacto 16830789056) se puede descargar desde el [run final](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49437352985); también se incluye en la entrega académica. Resultado PASS, código 0, 123 archivos analizados, cero hallazgos nuevos/bloqueantes en el único archivo cambiado, 92 hallazgos potenciales preexistentes. No implica ausencia absoluta de vulnerabilidades. La notificación se activa en PR con fallo de análisis, no en todos los pushes post-merge. Los escenarios históricos no se reejecutaron tras la última modificación; los controles del cierre sí fueron ejecutados y aprobados en GitHub.
