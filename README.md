# VulnMiner — Código y cinco notebooks SEMMA

> **Estado de entrega (14-12-2026):** [v1.0.1](https://github.com/Elxicor/VulnMiner/tree/v1.0.1) empaquetado e integrado con [SecureShop](https://github.com/Elxicor/Repositorio_Test_Proyecto). E01, E06 y E07 se integraron tras checks exitosos. E12 conservó el bloqueo y el log autenticado registró el fallo de Telegram. El check obligatorio `policy-guard` [pasó para un cambio ordinario](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412733359) y [bloqueó una modificación del workflow](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412838955). Consulte [trazabilidad](docs/ESTADO-Y-TRAZABILIDAD.md), [escenarios](docs/ESCENARIOS.md), [Telegram](docs/evidence/TELEGRAM-CONSOLIDADO.md), [integración](docs/INTEGRACION.md) y [defensa](docs/DEFENSA-Y-DEMO.md).

```sh
python -m pip install .
vulnminer scan /ruta/al/repositorio --output ./reportes --format all
```

Salidas: **0** análisis aprobado, **1** hallazgos bloqueantes, **2** error o cobertura mínima incumplida. El reporte JSON se conserva con cualquiera de ellas. La imagen local se construye con `docker build -t vulnminer:local .`. El modelo original se distribuye con SHA-256 y requiere `scikit-learn==1.9.1`.

Las categorías de [OWASP Top 10:2025](https://top10.owasp.org/2025/0x00_2025-Introduction/) y [OWASP API Security Top 10:2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/) están representadas; su presencia en la taxonomía **no prueba** detección completa. El conjunto original comparte 348 IDs de plantilla entre entrenamiento y prueba. La evaluación separada por plantilla está en `docs/evaluacion_agrupada.json`.

**Licencia:** GPL-2.0-only. La [atribución de OWASP Benchmark](NOTICE.md) y la [Dataset Card](docs/DATASET-CARD.md) describen origen y limitaciones del conjunto distribuido.

Entrega principal del proyecto. Conserva las cinco fases SEMMA en notebooks separados. El informe académico se entrega aparte. No se incluyen entornos virtuales ni librerías instaladas; `requirements.txt` enumera los paquetes necesarios.

## Archivos principales

- `notebooks/01_sample.ipynb`: selección del conjunto de datos, fuentes, etiquetas y particiones.
- `notebooks/02_explore.ipynb`: análisis de calidad, distribuciones, desbalance y patrones.
- `notebooks/03_modify.ipynb`: limpieza, características, vectorización y transformación.
- `notebooks/04_model.ipynb`: entrenamiento y comparación de clasificadores; guarda el modelo.
- `notebooks/05_assess.ipynb`: métricas, errores, validación y prueba funcional.
- `vulnminer/`: código necesario para dataset, características, modelo, escáner y CLI.
- `vulnminer/model_store/vulnminer_model.joblib`: modelo ya entrenado para usar la CLI sin entrenar de nuevo.
- `data/`: dataset etiquetado, muestra fuente, diccionario y mapeo CWE–OWASP.
- `demo_project/`: microservicios de prueba.
- `reportes/`: ejemplos de salida JSON y HTML.

## Requisitos e instalación (Windows PowerShell)

Se recomienda Python 3.12. Desde la carpeta raíz:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install -e .
python -m ipykernel install --user --name vulnminer --display-name "VulnMiner"
```

La instalación descarga las dependencias al entorno virtual local. No hay que copiar librerías dentro del proyecto.

## Ejecutar los cinco notebooks

Con el entorno activado, ejecuta:

```powershell
jupyter lab
```

Abre cada notebook y usa **Run All** en este orden. Selecciona el kernel **VulnMiner**:

1. `notebooks/01_sample.ipynb`
2. `notebooks/02_explore.ipynb`
3. `notebooks/03_modify.ipynb`
4. `notebooks/04_model.ipynb`
5. `notebooks/05_assess.ipynb`

Cada fase usa los datos y resultados de las anteriores. Las matrices transformadas, figuras y métricas adicionales se generan al ejecutar los notebooks; no se duplican en esta entrega. El dataset ya está incluido, por lo que no necesitas Kaggle para iniciar.

## Ejecutar la CLI

Desde la raíz del proyecto:

```powershell
vulnminer scan demo_project/proyecto-microservicios --format all --output reportes
```

Si PowerShell no reconoce `vulnminer`, usa:

```powershell
python -m vulnminer scan demo_project/proyecto-microservicios --format all --output reportes
```

Para escanear otro proyecto, reemplaza `demo_project/proyecto-microservicios` por su ruta. La CLI genera `analisis.json` y `analisis.html` en la carpeta de salida. Los hallazgos requieren verificación humana.

## Dataset y alcance

El dataset incluido tiene 3.296 registros etiquetados, de los cuales 1.704 son no vulnerables. Combina casos de OWASP Benchmark con ejemplos controlados/sintéticos identificados por su fuente. Las correspondencias CWE–OWASP son académicas, y los ejemplos sintéticos no demuestran generalización a APIs reales. El modelo es supervisado y el proyecto no utiliza LLM.
