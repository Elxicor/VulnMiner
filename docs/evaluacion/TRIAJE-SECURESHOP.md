# Triaje inicial de los 97 hallazgos de SecureShop

El escaneo original produjo 97 filas, con cinco pares de identificadores duplicados por ventanas de contexto solapadas. `scanner.py` ahora elimina esos duplicados; sobre la rama de remediación el escaneo posterior produjo 93 hallazgos únicos. Ambos análisis siguen **BLOCKED**; no se modificó el umbral para hacerlos pasar.

La matriz fila por fila está en [`triaje-secureshop-97.csv`](triaje-secureshop-97.csv). Clasificación comprobada hasta ahora:

| Estado | Filas | Motivo |
|---|---:|---|
| Vulnerabilidad real, corregida en PR pendiente | 6 | Contraseña estática de cuentas demo en `seed.ts` (incluye una fila duplicada); [PR #4](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/4). |
| Falso positivo técnico | 31 | Contextos verificados: Zod solo valida longitud del secreto; interfaz JWT sin valor; CORS efectivo por origen explícito; autenticación delegada; SQLAlchemy parametrizado; catálogo global con roles; DTO Pydantic con campos definidos; 18 filas de la rutina interna de semilla de productos, cuyo catálogo es estático y no emite HTML ni acepta solicitudes HTTP. |
| Pendiente de inspección o prueba específica | 60 | Se conserva el bloqueo. Incluye dependencias, configuración TLS, logs, endpoints y clasificaciones sin CWE o categoría. |

Las decisiones sobre asignación masiva se basan en los campos declarados en `product-service/app/schemas/{product,category,product_category}.py`. Falta una prueba de propiedades extra para cerrar esta revisión con evidencia dinámica. Los 60 restantes **no** se consideran seguros ni se suprimen del análisis.
