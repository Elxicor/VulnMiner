# Guía breve de demostración y defensa

## Demostración en GitHub

1. Abrir [ruleset ESPE](https://github.com/Elxicor/Repositorio_Test_Proyecto/rules/29501496): `dev`, `test`, `main`; PR y checks `espe-gate` y `policy-guard` obligatorios, sin bypass. Las aprobaciones generales están en cero por decisión del propietario.
2. Mostrar [E01](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/6) y [E06](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/11): checks completos y merges a `dev` y `test`.
3. Mostrar [E07](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/13): checks aprobados y merge a `main` (`543514f`).
4. Mostrar saltos rechazados: [E03](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/1), [E04](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/3), [E05](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/8).
5. Mostrar [E02 y E10](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/9): primer commit `7d3f546` bloqueado por CWE-798 y [run de Telegram](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49407284484); commit correctivo `cdaa2a9` y [checks reejecutados](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49407614979).
6. Mostrar [E08 y E12](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/12): modelo de prueba con checksum inválido, salida 2; Chat ID deliberadamente inválido, gate sigue fallido. No integrar esta rama.
7. Mostrar [E09](https://github.com/Elxicor/Repositorio_Test_Proyecto/pull/10): fallan prueba unitaria y gate. Mostrar [E11](evidence/E11-direct-push.md): rechazo `GH013` a push directo.
8. Abrir artefactos JSON desde los runs. Para Telegram, mostrar el paso remoto exitoso y, las capturas de recepción E02 y E08 conservadas en la documentación de evidencias.

## Comandos de reproducción local

```sh
python -m pip install .
vulnminer version
vulnminer scan ../SecureShop --mode full --output reportes/full --format json
vulnminer scan ../SecureShop --mode diff --base 55ee628743de3338706b961700e63714f6946b58 --head 4348be53d152c971cd0ad3b44098b821590d7a7d --output reportes/diff --format json
python -m pytest -q tests/test_ci_contract.py
```

El código 0 significa PASS; 1, hallazgo bloqueante; 2, fallo de modelo, configuración o cobertura. El JSON persiste ante error. En un PR se ejecuta el modelo sobre el repositorio y se aplica la decisión a hallazgos en archivos modificados; el reporte conserva los preexistentes. La misma transformación del artefacto se usa en entrenamiento e inferencia.

## Preguntas de defensa

**¿Por qué no aceptar F1 0,96 como prueba de generalización?** Porque 348 IDs de plantilla aparecen en entrenamiento y prueba. La partición agrupada exploratoria obtuvo F1 binario 0,7446 con SVM lineal; es otra tarea y no sustituye una evaluación multietiqueta independiente.

**¿Qué garantiza el bloqueo?** El ruleset exige PR, `espe-gate` y `policy-guard`. Este agrega resultados de análisis, compilación y pruebas del stack. Una rama inválida, fallo de modelo, prueba fallida o hallazgo bloqueante hace fallar el gate.

**¿Telegram puede cambiar BLOCKED a PASS?** No. La notificación se ejecuta en un job separado y sin checkout del PR. En E12 el log autenticado registró `Telegram notification failed`, mientras el gate siguió fallido. El job figura como éxito por `continue-on-error`, una limitación visible del workflow.

**¿Cubre todas las categorías OWASP?** La taxonomía representa las diez categorías web de 2025 y las diez API de 2023, pero la detectabilidad del modelo es parcial. No se debe confundir representación con cobertura probada.

**¿Cómo se reutiliza?** Fijando un SHA del [workflow reutilizable](../.github/workflows/security.yml) o la [acción](../action.yml). El [segundo consumidor](https://github.com/Elxicor/VulnMiner-Consumer-Demo/actions/runs/49348293519) ejecutó el workflow sin copiar el motor.

**¿Cuál es el riesgo pendiente?** Los hallazgos antiguos de SecureShop requieren triaje adicional y el modo diferencial v1.0.1 decide por archivo, no por línea ni regresión semántica. La restricción inicial de GitHub para `pull_request_target` quedó resuelta mediante una política de Actions limitada al workflow: `policy-guard` [aprueba cambios ordinarios](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412733359) y [bloquea cambios al pipeline](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49412838955). Véase [informe](INFORME-DE-EJECUCION.md).

**¿Qué queda por mejorar respecto al PDF?** Los controles post-merge de dev (5.4) y la validación final diferenciada (5.6) se verificaron en el cierre. Quedan límites de cobertura y generalización del modelo y la necesidad de defensa individual.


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

## Demostración final
Abra primero `ENLACES_REPOSITORIOS.txt`, luego el run final, el job register-stable y los artefactos. La ejecución E02/E08 es histórica: reproduzca únicamente en una rama de laboratorio o consumidor de prueba si el docente solicita ejecución en vivo, nunca en main.
