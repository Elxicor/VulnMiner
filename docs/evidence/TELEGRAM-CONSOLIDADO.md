# Evidencias de notificación mediante Telegram

Fecha de las ejecuciones: 14 de diciembre de 2026. El grupo de alertas recibió los mensajes mostrados en las capturas auténticas aportadas por el usuario. No se incluyen los valores de los secretos. El job de notificación se ejecuta sin checkout del código del PR y utiliza HTTPS.

| Caso | Ejecución | Resultado |
|---|---|---|
| E02 | [Run 49407284484](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49407284484) | Detección y bloqueo; recepción visual confirmada, 1 hallazgo de severidad alta (A07:2025, API2:2023). |
| E08 | [Run 49408138497](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49408138497) | Error del modelo (código 2), notificación ERROR recibida; 0 hallazgos no implica seguridad. |
| E03 | [Run 49400532845](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49400532845) | Evidencia del job remoto disponible; no se aportó captura específica de este mensaje. |
| E12 | [Job 152077109925](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49408424289/job/152077109925) | `Telegram notification failed`, salida 1 del paso; `espe-gate` siguió fallido. El código HTTP exacto no aparece en el extracto. |

## Capturas originales

### E02 / PR #9

Bloqueo por una vulnerabilidad controlada: 1 hallazgo, A07:2025 y API2:2023, severidad alta. [Ejecución](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49407284484).

![E02 / PR #9](E02_PR09_bloqueo.png)

### E08 / PR #12

Error de ejecución del modelo: 0 hallazgos; no equivale a un análisis seguro. [Ejecución](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49408138497).

![E08 / PR #12](E08_PR12_error_modelo.png)

### PR #6 (histórico)

97 hallazgos potenciales en un análisis anterior a la integración exitosa. [Ejecución](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49403564575).

![PR #6 (histórico)](PR06_alerta_historica.png)

### PR #5 (histórico)

97 hallazgos potenciales antes de aplicar la corrección diferencial. [Ejecución](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49401362098).

![PR #5 (histórico)](PR05_alerta_historica.png)

Las capturas del PR #5 y #6 corresponden a ejecuciones anteriores, no a sus resultados finales. Los 97 hallazgos son predicciones, no vulnerabilidades confirmadas. La captura E08 es distinta de la prueba E12, donde deliberadamente se impidió el envío. El error de Telegram no cambia el veredicto del gate.

Extracto E12: [registro saneado](E12-telegram-log-extract.txt).
