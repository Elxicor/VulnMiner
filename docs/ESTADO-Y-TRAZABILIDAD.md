# Estado verificable y trazabilidad (14-12-2026)

La especificación académica es `proyecto_integrador_segundo_parciall (1).pdf` (17 páginas). **Este documento no certifica cumplimiento total.** VulnMiner está publicado bajo GPL-2.0 en [Elxicor/VulnMiner](https://github.com/Elxicor/VulnMiner), versión `v1.0.0` (`2c3167949831f4cca62eaef4bb0ddaa14498d1da`). Pasó [selftest y acción compuesta](https://github.com/Elxicor/VulnMiner/actions/runs/49347443263). El [segundo consumidor independiente](https://github.com/Elxicor/VulnMiner-Consumer-Demo/actions/runs/49348293519) ejecutó con éxito el workflow `workflow_call` genérico. En SecureShop se activó el [ruleset ESPE](https://github.com/Elxicor/Repositorio_Test_Proyecto/rules/29501496) sobre `dev`, `test` y `main`; un push directo a `dev` fue rechazado por GitHub con `GH013`. Los PRs [E03](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/1) y [E04](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/3) quedaron bloqueados. El [PR #2](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/2) pasó compilación, unitarias y stack en [GitHub Actions](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49350898663), pero el escáner aún bloquea por hallazgos. El [PR #4](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/4) corrige la contraseña fija de cuentas de demostración. @Dval05 ya aceptó la invitación; @DavidPilaguano continúa pendiente. @Dval05 abrió el [PR #5](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/5) de CODEOWNERS, pendiente de revisión y del escáner.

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
| R07 | 4.1/p3 | Trazabilidad de cambios y decisiones | `vulnminer/gitdiff.py`, reporte JSON | Sin PR real | Parcial |
| R08 | 4.2/p4 | Prohibir push directo a dev/test/main | Ruleset remoto | [Ruleset activo](https://github.com/Elxicor/Repositorio_Test_Proyecto/rules/29501496); push directo a `dev` rechazado `GH013` | GitHub: `dev` probado; `test`/`main` configurados |
| R09 | 4.2/p4 | Integrar solo mediante PR | Ruleset remoto | Push a `dev` rechazado con mensaje «Changes must be made through a pull request» | GitHub: `dev` probado |
| R10 | 4.2/p4 | Checks obligatorios | Ruleset remoto; `espe-gate` | API pública confirma `required_status_checks` con `espe-gate` | GitHub: configurado; verificación de PR pendiente |
| R11 | 4.2/p4 | Validar ramas origen/destino | `vulnminer/branches.py` | `test_branch_matrix` | Local |
| R12 | 4.2/p4 | Impedir salto de etapas | `vulnminer/branches.py`, workflow reutilizable | `test_branch_matrix`; sin check remoto requerido | Parcial |
| R13 | 4.2/p4 | Evitar bypass | Ruleset remoto | API confirma lista de bypass vacía; push del propietario rechazado | GitHub: verificado para push a `dev` |
| R14 | 4.2/p4 | Configurar checks requeridos | Ruleset remoto | API confirma `espe-gate`, política estricta y un revisor requerido | GitHub: configurado |
| R15 | 4.2/p4 | Reejecutar al incorporar commits | Evento `pull_request synchronize` en consumidor | Sin ejecución remota | Pendiente |
| R16 | 4.2/p4 | Proteger pipeline y modelo | CODEOWNERS + ruleset remoto | Revisión de CODEOWNERS exigida; falta intento adversarial | Parcial |
| R17 | 4.3/p6 | Identificar archivos modificados con git diff | `vulnminer/gitdiff.py` | Prueba pendiente | Parcial |
| R18 | 4.3/p6 | Ejecutar modelo por CLI con contexto | `vulnminer/cli.py`, `scanner.py` | Escaneo SecureShop | Local |
| R19 | 4.3/p6 | Reutilizar transformaciones SEMMA | `features.py`, artefacto | Escaneo local | Local |
| R20 | 4.3/p6 | OWASP Top 10 2025 y API | `taxonomy.py` | Catálogo local; fuente oficial no verificada en esta auditoría | Parcial |
| R21 | 4.3/p6-7 | JSON con campos mínimos | `cli.py`, `report.py`, `schemas/report-v1.schema.json` | JSON de SecureShop validado con `jsonschema` | Local |
| R22 | 4.3/p7 | Salidas 0,1,2 | `cli.py`, `policy.py` | 0 en segundo consumidor, 1 en SecureShop, 2 en tests | Local |
| R23 | 4.3/p7 | Error del análisis bloquea | `cli.py` | `test_error_keeps_report` | Local |
| R24 | 4.3/p7 | Conservar reportes | `cli.py` | `test_error_keeps_report` | Local |
| R25 | 4.4/p8 | Pipeline: evento, ramas, checkout, entorno, diff, modelo, política, pruebas, artefactos, notificación, checks | `.github/workflows/security.yml` | Solo escaneo y artefacto implementados; faltan controles | Parcial |
| R26 | Tabla 2/p9 | DEV: compilación, unitarias, integración, reportes, notificación | Consumidor SecureShop | [PR #2](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49350898663): build y stack exitosos; escáner y gate fallaron por hallazgos; notificación aislada ejecutada | Parcial |
| R27 | Tabla 2/p9 | TEST añade funcional, API, autenticación y autorización | Consumidor SecureShop | No conectado | Pendiente |
| R28 | Tabla 2/p9 | MAIN añade validación final | Consumidor SecureShop | No conectado | Pendiente |
| R29 | 4.5/p10-11 | Mensaje Telegram y secretos | `telegram.py`, job `notify` | Secretos instalados por usuario; [paso remoto](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49400532845/job/152049167162) success; sin captura de chat | Parcial |
| R30 | Tabla 3/p12 | E01–E12 | `docs/ESCENARIOS.md` | E03, E04 y E11 con bloqueo remoto; otros escenarios pendientes | Parcial |
| R31 | 6/p15 | Entregables y evidencia | Carpeta proyecto | No está completa | Parcial |
| R32 | Tablas 4-5/p16 | Defensa tecnológica e individual | `docs/ESTADO-Y-TRAZABILIDAD.md` | Defensa individual aún no realizada | Pendiente |

## Condiciones externas para demostrar cumplimiento

1. Agregar secretos Telegram únicamente al entorno confiable de notificación y verificar un envío real.
2. Terminar la ejecución de los PRs E01–E12 en GitHub y registrar URLs, SHAs, reportes y evidencias reales. Un escaneo local nunca prueba que GitHub bloquee un merge.
3. Obtener un revisor independiente autorizado para las aprobaciones obligatorias. El autor no puede aprobar sus propios PRs.

No se ha creado ninguna evidencia externa simulada.
