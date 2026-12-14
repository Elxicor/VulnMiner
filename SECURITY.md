# Seguridad del proyecto

No envíe secretos ni código sensible en issues públicos. Reporte vulnerabilidades a los mantenedores mediante un aviso privado de GitHub Security Advisories en este repositorio.

El modelo `joblib` se carga únicamente desde el paquete y con SHA-256 verificado. No se aceptan modelos externos por CLI. La comprobación de integridad no sustituye la protección de ramas y revisiones de archivos críticos. Ejecute VulnMiner desde una referencia Git inmutable y configure `security-gate` como check requerido en el consumidor.

Los resultados del modelo son hallazgos potenciales. El dataset y la evaluación tienen limitaciones documentadas en `docs/DATASET-CARD.md`.
