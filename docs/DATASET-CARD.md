# Dataset Card — dataset.csv

- **Versión auditada:** 14-12-2026, 3296 filas.
- **Etiqueta:** `vulnerable` binaria, `vuln_type`, CWE y etiquetas OWASP multietiqueta.
- **Fuentes:** 1940 ejemplos `synthetic-controlled`, 262 `synthetic-benign`, 1094 `owasp-benchmark-1.2`.
- **Procedencia externa:** [OWASP Benchmark Java](https://github.com/OWASP-Benchmark/BenchmarkJava), GPL-2.0. La función `vulnminer/benchmark.py` descarga la rama `master`, sin commit fijado; por ello la procedencia exacta del caché original no es plenamente reproducible. El caché distribuido en `data/raw/benchmark_java_sample.csv` conserva la muestra utilizada.
- **Tratamiento:** se retiran cabeceras, imports y nombres de rutas/servlets que delatan categorías. Se conservan fragmentos de código bajo GPL-2.0 con atribución en `NOTICE.md`.
- **Distribución:** 1704 seguros, 1592 vulnerables; Java 1466, Python 619, JavaScript 563, TypeScript 237, además de configuraciones.
- **Calidad:** no hay código exactamente duplicado, pero 348 IDs de plantilla aparecen tanto en train como en test. Esto invalida una interpretación de test independiente por plantilla.
- **Limitaciones:** datos sintéticos, posibles etiquetas imperfectas, ausencia de revisión manual exhaustiva, sesgo por lenguaje y framework, falta de evaluación longitudinal sobre CVEs reales. No usar el dataset ni las métricas originales como garantía de detección universal.
- **Evaluación nueva:** `scripts/evaluate_grouped.py` separa por `template_id` y registra métricas binarias en `docs/evaluacion_agrupada.json`. No sustituye al modelo multietiqueta desplegado.
