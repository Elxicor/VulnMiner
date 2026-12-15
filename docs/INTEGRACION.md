# Incorporación de VulnMiner a otro repositorio

## Actualización del 15/12/2026

El SHA propuesto para integrar las mejoras publicadas es `98b905963461c1c6971832095c878a49e5542030`. La versión histórica v1.0.1 y las ejecuciones indicadas más abajo conservan su identidad original. El [parche de SecureShop](actualizacion-secureshop.patch) sustituye las tres referencias del motor del workflow vigente de `dev`. La integración remota rechazó crear la rama con HTTP 403; el parche queda preparado para un PR revisado hacia `dev`. El procedimiento y los enlaces están en [ENLACES-OFICIALES.md](ENLACES-OFICIALES.md).

## Estado de disponibilidad

La instalación local `pip install .`, wheel y Docker están verificadas. VulnMiner es público en [Elxicor/VulnMiner](https://github.com/Elxicor/VulnMiner) bajo GPL-2.0-only. La versión v1.0.1 corresponde al SHA `bee4bcb5854a7ba87bd6e679d70c179672658307`. No existe publicación en PyPI. La [acción compuesta](https://github.com/Elxicor/VulnMiner/actions/runs/49347443263) y el [workflow reutilizable en un segundo consumidor](https://github.com/Elxicor/VulnMiner-Consumer-Demo/actions/runs/49348293519) se ejecutaron en GitHub. La corrección diferencial v1.0.1 se probó localmente y su ejecución remota se registra en `docs/ESCENARIOS.md`.

## Instalación local

Desde la carpeta de VulnMiner:

```sh
python -m pip install .
vulnminer version
vulnminer doctor
vulnminer init /ruta/al/repositorio --profile generic
vulnminer validate-config /ruta/al/repositorio
vulnminer scan /ruta/al/repositorio --output ./reportes --format all
```

`scan` retorna 0 si completa con política aprobada, 1 con hallazgos bloqueantes y 2 ante error o cobertura obligatoria insuficiente. El reporte `analisis.json` se guarda incluso con código 2. Un archivo no soportado u omitido **no equivale a archivo seguro**.

## Docker

```sh
docker build -t vulnminer:local .
docker run --rm --mount type=bind,source=/ruta/al/repositorio,target=/repo,readonly vulnminer:local scan /repo --output /tmp/report
```

Para conservar reportes, agregar otro volumen de salida en `/report` y pasar `--output /report`.

## GitHub Actions

Un consumidor puede invocar `action.yml` o `.github/workflows/security.yml`. El workflow requiere `tool_repository` y `tool_ref`; use el SHA completo de una versión revisada. En SecureShop, `espe-gate` y `policy-guard` son los checks requeridos por el [ruleset activo](https://github.com/Elxicor/Repositorio_Test_Proyecto/rules/29501496). El workflow reutilizable ejecuta análisis diferencial en PR y conserva los hallazgos preexistentes en el JSON sin atribuirlos al cambio.

Ejemplo para un repositorio externo:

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

El perfil ESPE requiere checks de compilación, unitarias, integración, funcionales, API, autenticación/autorización y verificación final. SecureShop ejecuta compilación, unitarias, integración, funcionales, API y autenticación/autorización en `.github/workflows/espe-security.yml`; la validación final diferenciada y el post-merge de dev se verificaron en el cierre; los resultados de cada PR deben verificarse antes de declararlos aprobados. Las ramas `dev`, `test` y `main` están cubiertas por el ruleset, que exige PR y checks `espe-gate` y `policy-guard`, sin aprobaciones generales ni bypass según el cierre.

## Telegram

Crear bot con BotFather, obtener el chat ID desde una conversación autorizada y guardar `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` como GitHub Secrets. El workflow incluye un job de notificación separado que descarga únicamente el JSON y **no hace checkout del código del PR**. El módulo local admite `vulnminer notify reportes/analisis.json`. El usuario verificó un envío con PowerShell y el [paso remoto de GitHub Actions](https://github.com/Elxicor/Repositorio_Test_Proyecto/actions/runs/49400532845/job/152049167162) terminó correctamente; las capturas E02 y E08 conservadas en la documentación de evidencias acreditan la recepción en el chat. El bot usa HTTPS y timeout. Nunca registrar el token ni adjuntar código fuente.

## Cobertura real

El modelo se entrenó con Java, JavaScript, TypeScript, Python y formatos de configuración incluidos en el dataset. PHP, C#, Go, Kotlin y Ruby no están soportados por el detector actual. La integración en GitHub Actions no implica capacidad para detectar todas las vulnerabilidades de esos lenguajes. Consultar `docs/auditoria_modelo.json` antes de interpretar la confianza del modelo como evidencia de generalización.

Fuentes de taxonomía: [OWASP Top 10:2025](https://top10.owasp.org/2025/0x00_2025-Introduction/) y [OWASP API Security Top 10:2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/).
