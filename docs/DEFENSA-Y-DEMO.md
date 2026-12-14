# Guía breve de demostración y defensa

## Demostración en GitHub

1. Abrir [ruleset ESPE](https://github.com/Elxicor/Repositorio_Test_Proyecto/rules/29501496): `dev`, `test`, `main`; PR y check `espe-gate` obligatorios, sin bypass. Las aprobaciones generales están en cero por decisión del propietario.
2. Mostrar [E01](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/6) y [E06](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/11): checks completos y merges a `dev` y `test`.
3. Mostrar [E07](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/13): checks aprobados y merge a `main` (`543514f`).
4. Mostrar saltos rechazados: [E03](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/1), [E04](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/3), [E05](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/8).
5. Mostrar [E02 y E10](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/9): primer commit `7d3f546` bloqueado por CWE-798 y [run de Telegram](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49407284484); commit correctivo `cdaa2a9` y [checks reejecutados](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49407614979).
6. Mostrar [E08 y E12](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/12): modelo de prueba con checksum inválido, salida 2; Chat ID deliberadamente inválido, gate sigue fallido. No integrar esta rama.
7. Mostrar [E09](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/10): fallan prueba unitaria y gate. Mostrar [E11](evidence/E11-direct-push.md): rechazo `GH013` a push directo.
8. Abrir artefactos JSON desde los runs. Para Telegram, mostrar el paso remoto exitoso y, si existe, el mensaje recibido en el chat real. No atribuir recepción visual si no se conserva esa evidencia.

## Comandos de reproducción local

```sh
python -m pip install .
vulnminer version
vulnminer scan ../secure-shop --mode full --output reportes/full --format json
vulnminer scan ../secure-shop --mode diff --base BASE_SHA --head HEAD_SHA --output reportes/diff --format json
python -m pytest -q tests/test_ci_contract.py
```

El código 0 significa PASS; 1, hallazgo bloqueante; 2, fallo de modelo, configuración o cobertura. El JSON persiste ante error. En un PR se ejecuta el modelo sobre el repositorio y se aplica la decisión a hallazgos en archivos modificados; el reporte conserva los preexistentes. La misma transformación del artefacto se usa en entrenamiento e inferencia.

## Preguntas de defensa

**¿Por qué no aceptar F1 0,96 como prueba de generalización?** Porque 348 IDs de plantilla aparecen en entrenamiento y prueba. La partición agrupada exploratoria obtuvo F1 binario 0,7446 con SVM lineal; es otra tarea y no sustituye una evaluación multietiqueta independiente.

**¿Qué garantiza el bloqueo?** El ruleset exige PR y `espe-gate`. Este agrega resultados de análisis, compilación y pruebas del stack. Una rama inválida, fallo de modelo, prueba fallida o hallazgo bloqueante hace fallar el gate.

**¿Telegram puede cambiar BLOCKED a PASS?** No. La notificación se ejecuta en un job separado y sin checkout del PR. En E12 el log autenticado registró `Telegram notification failed`, mientras el gate siguió fallido. El paso figura como éxito por `continue-on-error`, una limitación visible del workflow.

**¿Cubre todas las categorías OWASP?** La taxonomía representa las diez categorías web de 2025 y las diez API de 2023, pero la detectabilidad del modelo es parcial. No se debe confundir representación con cobertura probada.

**¿Cómo se reutiliza?** Fijando un SHA del [workflow reutilizable](../.github/workflows/security.yml) o la [acción](../action.yml). El [segundo consumidor](https://github.com/Elxicor/VulnMiner-Consumer-Demo/actions/runs/49348293519) ejecutó el workflow sin copiar el motor.

**¿Cuál es el riesgo pendiente?** Los hallazgos antiguos de SecureShop requieren triaje adicional y el modo diferencial v1.0.1 decide por archivo, no por línea ni regresión semántica. La restricción inicial de GitHub para `pull_request_target` quedó resuelta mediante una política de Actions limitada al workflow: `policy-guard` [aprueba cambios ordinarios](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412733359) y [bloquea cambios al pipeline](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412838955). Véase [informe](INFORME-DE-EJECUCION.md).
