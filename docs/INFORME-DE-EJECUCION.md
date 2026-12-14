# Informe de ejecución verificable — 14 de diciembre de 2026

## Resumen y alcance

VulnMiner pasó de una entrega SEMMA con CLI de escaneo a un paquete con política de bloqueo, integridad del modelo, análisis diferencial básico, reportes JSON/HTML/SARIF, Docker, acción y workflow reutilizables preliminares. Se publicó en [GitHub](https://github.com/Elxicor/VulnMiner), bajo GPL-2.0, y la acción compuesta y las pruebas pasaron en [GitHub Actions](https://github.com/Elxicor/VulnMiner/actions/runs/49347072612). **No cumple todavía íntegramente la especificación académica.** No se realizaron PRs de escenarios, rulesets ni envíos reales de Telegram. La entrega académica depende de completar y verificar esos controles.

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
  J --> G[GitHub Actions, prototipo]
  J --> T[Telegram, módulo local]
```

El workflow remoto todavía no está conectado a SecureShop ni ejecuta todos los controles de la Tabla 2. Los secretos no se utilizaron durante las pruebas locales.

## Modelo y dataset

El artefacto original declara F1 macro 0.9586 y F1 micro 0.9829. La auditoría detectó 348 IDs de plantilla compartidos entre el split de entrenamiento y prueba. Una evaluación nueva **solo binaria** con separación por plantilla obtuvo F1 de prueba 0.7134 con regresión logística y 0.7446 con SVM lineal. Esta comparación no mide el mismo problema multietiqueta y no justifica reemplazar el modelo. Los resultados reproducibles están en `docs/auditoria_modelo.json` y `docs/evaluacion_agrupada.json`.

## Pruebas y escenarios

Se ejecutaron pruebas de ramas, reportes de error, integridad, configuración inválida, códigos 0/2, Git diff y fallo de Telegram simulado. En la última ejecución hubo 11 pruebas aprobadas localmente y en GitHub Actions; el reporte JSON de SecureShop pasó el esquema JSON. El escaneo de SecureShop produjo 97 hallazgos potenciales, código 1; el segundo consumidor local produjo 0 hallazgos, código 0. Docker ejecutó el escaneo de SecureShop y devolvió 1. El wheel se construyó y pudo importarse desde un directorio externo. La cobertura total medida antes de las últimas pruebas fue 29 %, por debajo del objetivo.

Los escenarios E01–E12 permanecen **pendientes de evidencia real**. Ver `docs/ESCENARIOS.md`. No se realizaron pushes directos de prueba ni se enviaron mensajes de Telegram.

## OWASP y limitaciones

La taxonomía representa las diez categorías de Top 10:2025 y las diez de API Security:2023, pero el clasificador original declara tres categorías API sin evaluación. La representación no acredita detección completa. La cobertura real solo tiene evidencia de ejemplos de Java, JavaScript, TypeScript, Python y configuraciones presentes en el dataset. PHP, C#, Go, Kotlin y Ruby no tienen detector implementado. Se requieren validación de licencias y procedencia detallada del dataset, revisión de falsos positivos, partición multietiqueta por proyecto/plantilla y evaluación en proyectos independientes.

## Repositorios y acciones externas necesarias

SecureShop conserva `origin` hacia `Elxicor/Repositorio_Test_Proyecto`; se crearon las ramas `dev` y `test` a partir de `main`, todavía sin protección. VulnMiner no tenía repositorio Git al inicio y ahora está publicado. Para completar la tarea se requiere conectar SecureShop al workflow versionado, proteger ramas, configurar checks y revisiones requeridos, habilitar notificación con secretos y ejecutar E01–E12 con URLs y SHAs reales. El `gh` CLI no estaba disponible. No se modificó el código de SecureShop ni su visibilidad.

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

Código en `vulnminer/`; modelo y manifiesto en `vulnminer/model_store/`; cinco notebooks en `notebooks/`; dataset en `data/`; wheel en `dist/`; workflow en `.github/workflows/security.yml`; acción en `action.yml`; Dockerfile en raíz; reportes locales en `reportes/`; esquema en `schemas/`; pruebas en `tests/`; documentación en `docs/`. No existen evidencias remotas de GitHub ni Telegram.

## Criterios del docente (Tablas 4 y 5)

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
