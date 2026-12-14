# Avisos de origen y licencia

VulnMiner y el dataset distribuido en este repositorio se publican bajo **GPL-2.0-only**. El texto íntegro se encuentra en `LICENSE`.

`data/dataset.csv` y `data/raw/benchmark_java_sample.csv` incluyen 1.094 registros derivados de **OWASP Benchmark Java 1.2**, del proyecto [OWASP Benchmark](https://github.com/OWASP-Benchmark/BenchmarkJava), también publicado bajo GPL-2.0. Se descargaron clases Java y etiquetas de `expectedresults-1.2.csv` y se normalizaron en `vulnminer/benchmark.py`: se retiraron cabeceras, imports, nombres de prueba y anotaciones para reducir fuga de etiquetas. La retirada de cabeceras de los fragmentos no elimina el aviso de licencia del conjunto original; este archivo conserva atribución explícita y remite al código y licencia originales.

Los restantes registros son ejemplos sintéticos controlados generados por el proyecto. No se incorporaron datasets externos desde `data/external/` en la versión auditada. Los notebooks y el modelo entrenado se distribuyen junto con los datos para reproducibilidad; las métricas históricas tienen las limitaciones documentadas en `docs/DATASET-CARD.md`.

La clasificación OWASP se basa en los catálogos [Top 10:2025](https://top10.owasp.org/2025/0x00_2025-Introduction/) y [API Security Top 10:2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/). Los nombres de categorías y CWEs se usan para interoperabilidad; OWASP no avala este detector.
