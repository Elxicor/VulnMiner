# Registro de escenarios E01–E12

El PDF exige evidencia de Pull Requests, verificaciones, reglas de protección y Telegram en GitHub. Ninguno de estos escenarios se declara aprobado con pruebas locales. Los campos `commit`, `PR`, `URL de ejecución` y evidencia permanecen vacíos hasta una ejecución real.

| ID | Procedimiento requerido | Resultado esperado | Resultado local observado | Evidencia externa | Estado |
|---|---|---|---|---|---|
| E01 | PR feature/* → dev sin hallazgos bloqueantes | Merge habilitado | La CLI retorna 0 para un ejemplo seguro aislado | Pendiente | Pendiente |
| E02 | PR feature/* → dev vulnerable | Merge bloqueado y Telegram | Escaneo de demostración retorna 1 | Pendiente | Pendiente |
| E03 | PR feature/* → test | Bloqueado | Función de ramas rechaza | Pendiente | Pendiente |
| E04 | PR feature/* → main | Bloqueado | Función de ramas rechaza | Pendiente | Pendiente |
| E05 | PR dev → main | Bloqueado | Función de ramas rechaza | Pendiente | Pendiente |
| E06 | PR dev → test con controles exitosos | Merge habilitado | Función de ramas admite | Pendiente | Pendiente |
| E07 | PR test → main con controles exitosos | Merge habilitado | Función de ramas admite | Pendiente | Pendiente |
| E08 | Romper modelo en entorno controlado | Salida 2 y merge bloqueado | Modelo externo rechazado con 2 | Pendiente | Pendiente |
| E09 | Provocar fallo de prueba obligatoria | Merge bloqueado | Sin ejecución de suite del consumidor | Pendiente | Pendiente |
| E10 | Corregir E02 con nuevo commit | Pipeline vuelve a ejecutarse | Sin PR real | Pendiente | Pendiente |
| E11 | Push directo a rama protegida sin bypass | GitHub rechaza | `main` remoto figura sin protección | Pendiente | Pendiente |
| E12 | Fallar Telegram sin alterar bloqueo | Error registrado; merge bloqueado | Módulo desacoplado, sin ejecución remota | Pendiente | Pendiente |

Para cada ejecución posterior registrar: fecha, precondiciones, SHA del commit, número de PR, URL de ejecución, JSON, resultado, captura auténtica de la interfaz GitHub y acuse real de Telegram cuando aplique. No llenar estos campos con datos supuestos.
