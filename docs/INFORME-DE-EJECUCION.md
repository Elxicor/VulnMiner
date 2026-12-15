# Informe técnico de cierre — VulnMiner DevSecOps

**Desarrollo de Software Seguro · Proyecto Integrador Parcial II · ESPE**  
Fecha: 14 de diciembre de 2026. Revisión documental de la entrega existente.

## 1. Objetivo y resultado

Automatizar la detección y clasificación de vulnerabilidades de código en una arquitectura de microservicios, mediante el modelo de minería de datos SEMMA, GitHub Actions y Telegram. VulnMiner se distribuye como herramienta reutilizable bajo GPL-2.0-only. El proyecto consumidor SecureShop implementa la secuencia feature/* → dev → test → main. Se dispone de evidencia de los doce escenarios de la Tabla 3 del PDF; los controles posteriores al merge en dev y test, y la validación final de main con registro automático de versión estable, están implementados y verificados.

## 2. Arquitectura y flujo

```mermaid
flowchart TD
  PR[Pull Request: feature / dev / test / main] --> B[Validar ramas]
  PR --> A[Git diff + análisis contextual de VulnMiner]
  A --> M[TF-IDF + modelo SEMMA + taxonomía OWASP]
  M --> P[Política y códigos 0 / 1 / 2]
  P --> J[Reporte JSON / HTML / SARIF]
  J --> N[Notificación aislada por Telegram si falla análisis]
  PR --> T[Compilación + unitarias + stack y API]
  B --> G[espe-gate]
  P --> G
  T --> G
  PR --> H[policy-guard desde rama base]
  H --> R[Ruleset GitHub: ambos checks obligatorios]
  G --> R
  R -->|Todos los controles aprobados| MERGE[Merge habilitado]
  R -->|Fallo o check ausente| STOP[Merge bloqueado]
```

SecureShop incluye usuarios (NestJS), productos (FastAPI), órdenes (Spring Boot), gateway Traefik y bases de datos. Docker Compose levanta el stack de pruebas. El job `notify` no hace checkout del código del PR y lee el JSON como datos; los secretos se almacenan en GitHub Actions. El resultado de Telegram es independiente de `espe-gate`.

## 3. Implementación y modelo

El motor integra descubrimiento, segmentación, extracción de características TF-IDF y manuales, inferencia del modelo supervisado, taxonomía, severidad estimada y política de bloqueo. La CLI devuelve 0 para análisis aprobado, 1 para hallazgos bloqueantes y 2 para fallo o cobertura mínima incumplida. El JSON conserva hallazgos preexistentes. El workflow diferencial de v1.0.1 decide el bloqueo a partir de archivos modificados; no garantiza que todos los hallazgos antiguos estén corregidos. Se comprueba SHA-256 del artefacto joblib y se fija scikit-learn 1.9.1.

El conjunto incluye 3296 registros (1704 seguros, 1592 vulnerables) y cinco notebooks SEMMA. El modelo original declara F1 micro multietiqueta 0.9829 y macro 0.9586. La auditoría detectó 348 IDs de plantilla compartidos entre entrenamiento y prueba. La evaluación binaria agrupada obtuvo F1 0.7134 con regresión logística y 0.7446 con SVM. No se comparan directamente estas métricas con la tarea multietiqueta original. No se ha demostrado generalización exhaustiva. Las 20 categorías OWASP están representadas; API6, API9 y API10 carecen de evaluación suficiente. Java, Python, JavaScript, TypeScript y determinadas configuraciones son el alcance del detector; no se promete detección universal.

El escaneo histórico de SecureShop produjo 97 filas: 6 asociadas a la contraseña demo (incluye duplicado), 31 falsos positivos justificados y 60 sin revisión definitiva. El PR #4 de remediación no se declara integrado. El PR #6 actualizó dependencias de producción. No se modificaron los umbrales para aprobar integraciones.

## 4. Controles y evidencias

El [ruleset 29501496](https://github.com/Elxicor/Repositorio_Test_Proyecto/rules/29501496) protege dev/test/main y exige PR y los checks `espe-gate` y `policy-guard`, sin bypass según la exportación final. E11 acredita rechazo GH013 a push directo en dev. La restricción inicial de `pull_request_target` generó startup_failure; la política 33176 se limitó a `policy-guard.yml`. [Prueba de aprobación](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412733359) y [prueba de rechazo](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412838955) acreditan su comportamiento individual. La promoción posterior quedó acreditada por PR #26 y #27, con mantenimiento autorizado para el cambio protegido y restauración del ruleset.

El [registro E01–E12](ESCENARIOS.md) conserva enlaces, commits y resultados. [E07](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/13) se integró en main con SHA `543514f8830ba833bf94321a0bd8289e84b4541b`; [E12](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49408424289) registra fallo de Telegram y gate fallido. E02 y E08 disponen de capturas auténticas de recepción incorporadas a esta edición. El log de E12 no contiene el código HTTP exacto. El grupo recibió además las alertas históricas de PR #5 y #6.

El registro de E07 contiene comprobaciones de build, unitarias, integración, API, autenticación, autorización, integridad de BD y regresiones. La suite del motor registró 11 pruebas aprobadas en el entorno del desarrollo. La medición histórica de cobertura total fue 29%; CLI 70% y política 81% antes de las pruebas adicionales. Las pruebas finales del cierre se ejecutaron en GitHub; no se reejecutaron pruebas localmente durante el empaquetado.

## 5. Repositorios, instalación y reutilización

- [VulnMiner](https://github.com/Elxicor/VulnMiner): v1.0.1 (`bee4bcb5854a7ba87bd6e679d70c179672658307`), cierre documental original `905d796b445ff2484a248abc46e6bca6a8f9e1df`.
- [SecureShop](https://github.com/Elxicor/Repositorio_Test_Proyecto): main, versión final `4348be53d152c971cd0ad3b44098b821590d7a7d` (E07 histórico `543514f8830ba833bf94321a0bd8289e84b4541b`).
- [Segundo consumidor](https://github.com/Elxicor/VulnMiner-Consumer-Demo): [workflow genérico aprobado](https://github.com/Elxicor/VulnMiner-Consumer-Demo/actions/runs/49348293519), utiliza una revisión anterior a v1.0.1.

Desde la carpeta de VulnMiner, con Python 3.12:

```sh
python -m pip install .
vulnminer version
vulnminer scan ../secure-shop --mode full --output reportes/full --format all
python -m pytest -q tests
docker build -t vulnminer:local .
```

Para usar modo diferencial se requiere un repositorio Git con el historial y los SHA base/head disponibles. La copia ZIP no contiene `.git`. En un repositorio externo se invoca el workflow reutilizable con SHA fijo y se configuran los secretos y checks requeridos. Véase [INTEGRACION.md](INTEGRACION.md). No se necesita Jupyter para ejecutar la inferencia.

## 6. Cumplimiento de los criterios de entrega (Tabla 4)

| Criterio | Máximo | Evidencia y estado |
|---|---:|---|
| Arquitectura y organización | 1 | Tres repositorios, diagrama, modelo y stack. |
| Gestión y protección de ramas | 2 | Ruleset; E03–E05, E11; policy-guard probado; mantenimiento autorizado por SHA, aplicado y restaurado en PR #27. |
| Modelo y clasificación | 2 | SEMMA, taxonomía, códigos y JSON; cobertura parcial documentada. |
| GitHub Actions | 2 | E01/E06/E07, E08/E09/E10; controles diferenciados de 5.4/5.6 verificados con las ejecuciones post-merge finales. |
| Telegram | 1 | E02/E08 recepción visual; E12 fallo registrado sin desbloquear. |
| Escenarios y evidencias | 1 | Registro E01–E12, reportes y URLs. |
| Documentación | 1 | README, informe, trazabilidad, diagramas y guía. |

No se asigna una nota oficial. La defensa individual corresponde a la Tabla 5 y representa otros 10 puntos.

## 7. Limitaciones y pendientes precisos

1. Sección 5.4: verificada en run 49432887344 (dev).
2. Sección 5.6: verificada en run 49437352985 (main), incluido registro automático.
3. Cobertura y generalización del modelo, 60 filas pendientes de triaje y evaluación API6/API9/API10. No equivale a 60 vulnerabilidades reales.
4. `policy-guard` bloquea todas las rutas críticas; para mantenerlas se necesita procedimiento autorizado que conserve una protección equivalente. No desactivar controles como atajo.

Esta edición actualiza documentación, evidencia y la copia local exacta del workflow final publicado. No modifica los repositorios remotos ni el modelo.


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
