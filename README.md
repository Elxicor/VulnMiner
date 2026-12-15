# VulnMiner — Minería de datos aplicada a DevSecOps

> **Actualización de entrega (15-12-2026, Ecuador):** el motor publicado con las mejoras actuales es [`98b9059`](https://github.com/Elxicor/VulnMiner/commit/98b905963461c1c6971832095c878a49e5542030). La actualización de SecureShop está preparada mediante [parche](docs/actualizacion-secureshop.patch); su workflow de `dev` todavía usa el motor del cierre anterior. Consulte el [índice actualizado de enlaces oficiales y validaciones](docs/ENLACES-OFICIALES.md). Las evidencias del párrafo siguiente corresponden al cierre del 14 de diciembre.

> **Estado de entrega (14-12-2026, Ecuador):** VulnMiner [v1.0.1](https://github.com/Elxicor/VulnMiner/tree/v1.0.1) está integrado en [SecureShop](https://github.com/Elxicor/Repositorio_Test_Proyecto) y en un [segundo consumidor independiente](https://github.com/Elxicor/VulnMiner-Consumer-Demo). El [PR #27](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/27) se integró en `main` y la [validación final](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49437352985) registró automáticamente el tag [stable-4348be53d152](https://github.com/Elxicor/Repositorio_Test_Proyecto/tree/stable-4348be53d152). Los checks obligatorios `espe-gate` y `policy-guard` quedaron restaurados, con reglas activas y sin bypass. Consulte [trazabilidad](docs/ESTADO-Y-TRAZABILIDAD.md), [escenarios](docs/ESCENARIOS.md), [Telegram](docs/evidence/TELEGRAM-CONSOLIDADO.md), [integración](docs/INTEGRACION.md) y [defensa](docs/DEFENSA-Y-DEMO.md).

```sh
python -m pip install .
vulnminer scan /ruta/al/repositorio --output ./reportes --format all
```

Salidas: **0** análisis aprobado, **1** hallazgos bloqueantes, **2** error o cobertura mínima incumplida. El reporte JSON se conserva con cualquiera de ellas. La imagen local se construye con `docker build -t vulnminer:local .`. El modelo original se distribuye con SHA-256 y requiere `scikit-learn==1.9.1`.

Las categorías de [OWASP Top 10:2025](https://top10.owasp.org/2025/0x00_2025-Introduction/) y [OWASP API Security Top 10:2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/) están representadas; su presencia en la taxonomía **no prueba** detección completa. El conjunto original comparte 348 IDs de plantilla entre entrenamiento y prueba. La evaluación separada por plantilla está en `docs/evaluacion_agrupada.json`.

**Licencia:** GPL-2.0-only. La [atribución de OWASP Benchmark](NOTICE.md) y la [Dataset Card](docs/DATASET-CARD.md) describen origen y limitaciones del conjunto distribuido.

Entrega principal del proyecto. Conserva las cinco fases SEMMA en notebooks separados. El informe técnico y la trazabilidad se incluyen en `docs/`; las capturas de Telegram se conservan en `docs/evidence/`. No se incluyen entornos virtuales ni librerías instaladas; `requirements.txt` enumera los paquetes necesarios.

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
- `reportes/`: ejemplos de salida del análisis.

## Requisitos e instalación (Windows PowerShell)

Se recomienda Python 3.12. Desde la carpeta raíz:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[notebooks,test]"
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

## Entrenamiento reproducible

### Ampliación C/C++

El escáner reconoce `.c`, `.h`, `.cpp`, `.cc`, `.cxx`, `.hpp`, `.hh` y `.hxx`. El dataset se amplió a 3728 registros con 432 ejemplos controlados C/C++ generados por `vulnminer/native_dataset.py`.

Para reproducir el entrenamiento nativo: `python scripts/train_grouped.py --output-model data/models/c_cpp_candidate.joblib --output-report docs/entrenamiento_c_cpp.json`. El candidato y su checksum se conservan en `data/models/`; las métricas por lenguaje y particiones están en `docs/entrenamiento_c_cpp.json`. Este entrenamiento no sustituye automáticamente el artefacto aprobado de `vulnminer/model_store/`.

Ejecute `python scripts/train_grouped.py` para comparar ocho candidatos (regresión logística, SVM y Random Forest). El entrenamiento separa las plantillas con semillas 42/43, ajusta las características solo con entrenamiento y selecciona categorías, modelo y umbral con validación. La selección combina F1 binario y F1 macro de categorías. El test se evalúa después de fijar el ganador. Se rechazan particiones con código idéntico compartido.

El candidato se guarda en `tmp/trained_candidate.joblib`, con checksum; la comparación, métricas y trazabilidad quedan en `docs/entrenamiento_agrupado.json`. El notebook `04_model.ipynb` utiliza la misma función de entrenamiento. La publicación de un candidato se realiza actualizando conjuntamente el artefacto aprobado, su identidad y la versión de scikit-learn correspondiente.

El ajuste separa además un holdout de calibración por plantilla dentro del entrenamiento (semilla 44). Los candidatos SVM se calibran con ese holdout; la validación se reserva para selección y umbrales. Se elige un umbral binario y umbrales por categoría con al menos cinco positivos y cinco negativos de validación. Las categorías elegibles con menor soporte conservan 0.5; las no elegibles quedan desactivadas. La evaluación aplica primero la decisión binaria, como el escáner. El candidato conserva `label_thresholds` para reproducir esas decisiones.

## Ejecutar la CLI

El análisis Python combina el modelo con la comprobación `python-ast-sqli`: SQL construido por concatenación, interpolación o `.format()` y enviado a `execute`/`executemany` genera un hallazgo CWE-89 de severidad Alta. Esta comprobación usa el AST del archivo completo y no depende del umbral del modelo. El reporte identifica el detector; las consultas con valores enviados mediante parámetros separados no activan esta comprobación. La regresión del PR #33 de SecureShop está cubierta en `tests/test_sql_injection_regression.py`.

Desde la raíz del proyecto:

```powershell
vulnminer scan demo_project/proyecto-microservicios --format all --output reportes
```

Si PowerShell no reconoce `vulnminer`, usa:

```powershell
python -m vulnminer scan demo_project/proyecto-microservicios --format all --output reportes
```

Para escanear otro proyecto, reemplaza `demo_project/proyecto-microservicios` por su ruta. Con `--format all`, la CLI genera `analisis.json`, `analisis.sarif` y, si hay datos de microservicios disponibles, `analisis.html` en la carpeta de salida. Los hallazgos requieren verificación humana.

## Análisis completo y diferencial

```powershell
vulnminer version
vulnminer doctor
vulnminer scan ../SecureShop --mode full --format all --output reportes/full
```

Para el análisis diferencial se requiere un clon Git y dos commits existentes. Por ejemplo, desde VulnMiner, si el clon vecino de SecureShop se llama `SecureShop`:

```powershell
vulnminer scan ../SecureShop --mode diff --base 55ee628743de3338706b961700e63714f6946b58 --head 4348be53d152c971cd0ad3b44098b821590d7a7d --format all --output reportes/diff
```

El escaneo debe realizarse sobre el contenido del commit HEAD indicado. El modo diferencial separa los hallazgos según archivos modificados; conserva los preexistentes en `hallazgos_preexistentes` y no garantiza detección por línea ni ausencia de regresiones semánticas.

El modo diferencial verifica que `--head` corresponda al HEAD del checkout y rechaza cambios locales o archivos sin seguimiento no ignorados. La carpeta `.vulnminer-tool` se excluye de esa comprobación para permitir la integración de CI. Git no informa los archivos ignorados en esta verificación; para resultados reproducibles, use un checkout aislado y evite archivos de código ignorados adicionales.

La cobertura diferencial registra `archivos_evaluados` (archivos que produjeron unidades para el modelo), `archivos_modificados_evaluados`, `archivos_modificados_compatibles`, `archivos_modificados_no_evaluados` y `archivos_modificados_no_compatibles`. Un archivo compatible modificado sin unidades evaluadas provoca ERROR (2), incluso si se analizaron otros archivos. Cuando hay cambios compatibles, `minimum_coverage` se exige también sobre esos archivos modificados. Los cambios solo en formatos no soportados, como Markdown, no se cuentan como evaluados; siguen sujetos a los controles generales de cobertura del proyecto. Los archivos eliminados se registran en el diff y no se exigen como archivos evaluables del checkout actual.

El JSON y el HTML incluyen `archivos_omitidos`, con ruta relativa y motivo: `tamano_excedido` (más de 300 000 bytes), `formato_no_soportado`, `pruebas_excluidas`, `directorio_excluido`, `enlace_simbolico`, `sin_unidades_evaluables`, `codificacion_invalida` o `error_lectura`. Se registran las omisiones encontradas en las rutas recorridas; no es un inventario completo de carpetas que el descubrimiento no visita. La lectura acepta UTF-8 con o sin BOM y no descarta bytes inválidos. Los errores de lectura o codificación también aparecen en `errores_lectura` y provocan ERROR (2), aun si otros archivos se evaluaron correctamente. Las exclusiones intencionales y formatos no soportados se informan sin bloquear por sí solos; en modo diferencial sigue vigente el control de archivos compatibles modificados sin evaluar.

El descubrimiento y el escáner no siguen enlaces simbólicos ni puntos de reanálisis de Windows, incluidos enlaces en directorios antecesores. Los marcadores de tecnologías y Docker Compose se leen solo desde rutas internas sin enlaces; `.vulnminer.yml` se rechaza si está enlazado, incluso cuando su destino no existe. La evaluación con referencias de prueba también verifica que los archivos fuente permanezcan dentro del proyecto sin atravesar enlaces.

La identidad aprobada del modelo se fija en `vulnminer/model_identity.py`: SHA-256, versión de scikit-learn y revisión de origen del artefacto. El cargador exige coincidencia tanto del contenido como del checksum adjunto con esa identidad; cambiar ambos archivos no autoriza un modelo nuevo. Se deserializan los mismos bytes verificados en memoria, sin reabrir el artefacto. Los reportes JSON y HTML incorporan `procedencia_modelo`. Para publicar otro modelo, se deben revisar el artefacto, su evaluación, el checksum y la identidad fijada en el código, y actualizar el SHA del motor usado por los consumidores mediante PR.

## Integración reutilizable en GitHub Actions

El motor se consume mediante el workflow reutilizable fijado a un SHA revisado. Ejemplo para un repositorio externo con rama `main`:

```yaml
name: VulnMiner Security
on:
  pull_request:
    branches: [main]
    types: [opened, synchronize, reopened]
jobs:
  security:
    uses: Elxicor/VulnMiner/.github/workflows/security.yml@98b905963461c1c6971832095c878a49e5542030
    with:
      tool_repository: Elxicor/VulnMiner
      tool_ref: 98b905963461c1c6971832095c878a49e5542030
```

- [SecureShop: workflow definitivo](https://github.com/Elxicor/Repositorio_Test_Proyecto/blob/4348be53d152c971cd0ad3b44098b821590d7a7d/.github/workflows/espe-security.yml).
- [Segundo consumidor: ejecución exitosa](https://github.com/Elxicor/VulnMiner-Consumer-Demo/actions/runs/49348293519).
- [Configuración y notificaciones Telegram](docs/INTEGRACION.md). Los valores de `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` se configuran como secretos, nunca en el código.

## Dataset y alcance

El dataset incluido tiene 3.296 registros etiquetados, de los cuales 1.704 son no vulnerables. Combina casos de OWASP Benchmark con ejemplos controlados/sintéticos identificados por su fuente. Las correspondencias CWE–OWASP son académicas, y los ejemplos sintéticos no demuestran generalización a APIs reales. El modelo es supervisado y el proyecto no utiliza LLM.

## Estado de cumplimiento y límites

Los doce escenarios tienen evidencia registrada; las capturas E02 y E08 acreditan recepción real. Se verificaron controles post-merge de dev/test y validación final diferenciada de main (PDF, secciones 5.4 y 5.6); el tag automático se registró en el run 49437352985. La cobertura de detección no es universal; los hallazgos preexistentes se reportan pero el modo diferencial decide por archivo modificado. Consulte [informe técnico](docs/INFORME-DE-EJECUCION.md) y [matriz de trazabilidad](docs/ESTADO-Y-TRAZABILIDAD.md). El reporte final registró PASS (código 0), 123 archivos analizados, cero hallazgos bloqueantes en el cambio integrado y 92 hallazgos potenciales preexistentes. Los doce escenarios históricos no se reejecutaron después de la última corrección; la validación final sí fue exitosa. PASS no certifica ausencia de vulnerabilidades.
