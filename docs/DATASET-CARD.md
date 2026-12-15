# Dataset Card — dataset.csv

## Ampliación C/C++

El dataset actual contiene 3728 registros: los 3296 originales y 432 fragmentos controlados nuevos (`synthetic-native-controlled`), 216 de C y 216 de C++. Cada lenguaje incorpora 108 casos seguros y 108 vulnerables. Los ejemplos cubren ejecución de comandos, SQL dinámico, secretos en logs y hashes débiles, con sus etiquetas CWE/OWASP. Son fragmentos para análisis estático generados por `vulnminer/native_dataset.py`, no programas ejecutados ni muestras tomadas de proyectos externos.

Las nueve familias nativas mantienen juntas sus variantes seguras e inseguras y sus versiones C/C++ mediante `template_id`; el entrenamiento usa esa agrupación para separar las particiones. El candidato entrenado se conserva en `data/models/c_cpp_candidate.joblib`, acompañado de su checksum. Las métricas y versiones están en `entrenamiento_c_cpp.json`. El modelo aprobado empaquetado conserva su identidad anterior; el candidato nativo requiere una promoción explícita para sustituirlo.

Resultado observado del candidato con características nativas: regresión logística C=100; 24 muestras de prueba C y 24 C++, cada conjunto con 12 positivas y 12 negativas, correspondientes a una familia de plantilla reservada. F1 binario y micro de categorías 1.0 en cada conjunto nativo controlado. En el conjunto de prueba combinado de todos los lenguajes: F1 binario 0.7196 y F1 micro de categorías 0.4955. Estos resultados pertenecen al candidato, no al artefacto aprobado anterior.

La auditoría siguiente describe el dataset original antes de la ampliación.

- **Versión auditada:** 14-12-2026, 3296 filas.
- **Etiqueta:** `vulnerable` binaria, `vuln_type`, CWE y etiquetas OWASP multietiqueta.
- **Fuentes:** 1940 ejemplos `synthetic-controlled`, 262 `synthetic-benign`, 1094 `owasp-benchmark-1.2`.
- **Procedencia externa:** [OWASP Benchmark Java](https://github.com/OWASP-Benchmark/BenchmarkJava), GPL-2.0. La función `vulnminer/benchmark.py` descarga la rama `master`, sin commit fijado; por ello la procedencia exacta del caché original no es plenamente reproducible. El caché distribuido en `data/raw/benchmark_java_sample.csv` conserva la muestra utilizada.
- **Tratamiento:** se retiran cabeceras, imports y nombres de rutas/servlets que delatan categorías. Se conservan fragmentos de código bajo GPL-2.0 con atribución en `NOTICE.md`.
- **Distribución:** 1704 seguros, 1592 vulnerables; Java 1466, Python 619, JavaScript 563, TypeScript 237, además de configuraciones.
- **Calidad:** no hay código exactamente duplicado, pero 348 IDs de plantilla aparecen tanto en train como en test. Esto invalida una interpretación de test independiente por plantilla.
- **Limitaciones:** datos sintéticos, posibles etiquetas imperfectas, ausencia de revisión manual exhaustiva, sesgo por lenguaje y framework, falta de evaluación longitudinal sobre CVEs reales. No usar el dataset ni las métricas originales como garantía de detección universal.
- **Evaluación nueva:** `scripts/evaluate_grouped.py` separa por `template_id` y registra métricas binarias en `docs/evaluacion_agrupada.json`. No sustituye al modelo multietiqueta desplegado.
- **Evaluación multietiqueta agrupada:** `python scripts/evaluate_grouped_multilabel.py` usa un candidato fijo OneVsRest LogisticRegression y el mismo vectorizador de características. Ajusta el vectorizador solo con entrenamiento y selecciona el umbral con validación, sin usar el test para seleccionar categorías o hiperparámetros. Conserva las métricas de todas las etiquetas, sus soportes y las limitaciones de categorías no observadas. Registra los IDs de cada partición, el hash del dataset, las versiones del entorno y las intersecciones por plantilla entre las tres particiones en `docs/evaluacion_agrupada_multietiqueta.json`. Es una evaluación por fragmento del candidato exploratorio; no evalúa el pipeline completo ni demuestra generalización a proyectos externos. El modelo distribuido permanece intacto.
- **Resultado multietiqueta observado:** 2141 registros de entrenamiento, 550 de validación y 605 de prueba; cero intersecciones de plantilla entre cada par de particiones. F1 binario 0.7081; F1 micro de categorías 0.5900; F1 macro sobre las 20 categorías 0.4689 (incluye como cero las categorías sin soporte). A06:2025, API6:2023, API9:2023 y API10:2023 no tienen soporte de prueba en esta partición; las tres últimas tampoco tienen soporte de entrenamiento. No interpretar esas categorías como detección evaluada ni comparar directamente estos resultados con las métricas del modelo desplegado.
