# Evidencia de Telegram desde GitHub Actions

Fecha: 14 de diciembre de 2026. Los secretos permanecieron en GitHub Secrets; sus valores no se descargaron ni registraron.

| Caso | Ejecución | Resultado comprobable |
|---|---|---|
| Alerta E03 | [run 49400532845](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49400532845) | Job aislado y paso de Bot API exitosos; detalles en [evidencia E03](TELEGRAM-ACTIONS-E03.md). |
| Vulnerabilidad E02 | [run 49407284484, job 152073236373](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49407284484/job/152073236373) | `download-artifact` y paso `Notify Telegram without checking out PR code` exitosos. El código del paso exige `ok: true` de Bot API para salir con 0. |
| Fallo controlado E12 | [run 49408424289, job 152077109925](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49408424289/job/152077109925) | Log autenticado: `Telegram notification failed`, salida 1 del paso. El job continúa por `continue-on-error`; `espe-gate` permaneció fallido. [Extracto saneado](E12-telegram-log-extract.txt). |

No se conserva captura auténtica del chat. Las respuestas HTTP exactas de Telegram no se imprimen para evitar exponer datos. La evidencia acredita la ejecución de Bot API y el fallo controlado, no una inspección visual de la conversación.
